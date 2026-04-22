"""Torrent/stream provider abstraction.

Implements a provider interface with Comet as the real provider
and a mock provider for testing.
"""
import logging
import os
import re
import base64
import json
import httpx
from typing import List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

COMET_BASE = 'https://comet.elfhosted.com'
COMET_TIMEOUT = 30  # seconds (Comet can be slower as it searches multiple sources)


@dataclass
class ProviderResult:
    """Normalized result from a torrent provider."""
    title: str
    info_hash: str = ''
    magnet_url: str = ''
    size: int = 0  # bytes
    seeders: int = 0
    source: str = ''
    file_name: str = ''
    content_type: str = 'movie'  # 'movie' or 'episode'
    season: Optional[int] = None
    episode: Optional[int] = None
    file_idx: Optional[int] = None
    # Comet provides direct URLs via Real-Debrid
    direct_url: str = ''


def _build_comet_config() -> str:
    """Build the Comet configuration token with Real-Debrid credentials.
    
    Returns a base64-encoded config string for the URL path.
    """
    rd_token = os.environ.get('REAL_DEBRID_TOKEN', '')
    if not rd_token:
        logger.error('REAL_DEBRID_TOKEN not set, Comet will not return debrid results')
    
    config = {
        "maxResultsPerResolution": 10,
        "maxSize": 0,
        "cachedOnly": False,
        "sortCachedUncachedTogether": False,
        "removeTrash": True,
        "resultFormat": ["all"],
        "debridServices": [
            {
                "service": "realdebrid",
                "apiKey": rd_token,
            }
        ],
        "enableTorrent": False,
        "deduplicateStreams": True,
        "scrapeDebridAccountTorrents": False,
        "debridStreamProxyPassword": "",
        "languages": {
            "required": [],
            "allowed": [],
            "exclude": [],
            "preferred": ["en"]
        },
        "resolutions": {},  # Empty = all resolutions enabled
        "options": {
            "remove_ranks_under": 0,
            "allow_english_in_languages": True,
            "remove_unknown_languages": False
        }
    }
    
    config_json = json.dumps(config, separators=(',', ':'))
    return base64.b64encode(config_json.encode()).decode()


# Cache the config token (rebuilt on first use)
_comet_config_cache = None


def _get_comet_config() -> str:
    """Get or build the Comet config token."""
    global _comet_config_cache
    if _comet_config_cache is None:
        _comet_config_cache = _build_comet_config()
    return _comet_config_cache


def _parse_comet_stream(stream: dict, content_type: str = 'movie') -> Optional[ProviderResult]:
    """Parse a single Comet stream object into a ProviderResult.
    
    Comet returns standard Stremio stream objects with:
    - name: "[RD⚡] Comet 2160p"
    - description: "📄 filename\n📹 video info | 🔊 audio info\n⭐ quality | 🏷️ tag\n👤 seeders 💾 size 🔎 tracker\n🇬🇧"
    - url: direct Real-Debrid download link
    """
    try:
        name = stream.get('name', '') or ''
        description = stream.get('description', '') or ''
        direct_url = stream.get('url', '')
        info_hash = stream.get('infoHash', '')
        file_idx = stream.get('fileIdx')
        behavior_hints = stream.get('behaviorHints', {})
        
        # Parse the description for metadata
        lines = description.split('\n')
        
        # Extract filename from first line (after 📄 emoji)
        file_name = ''
        if lines:
            first_line = lines[0].strip()
            # Remove leading emoji/icon
            file_name = re.sub(r'^[📄📹🔊⭐🏷👤💾🔎\s]+', '', first_line).strip()
        
        # Extract size from description
        size = 0
        size_match = re.search(r'💾\s*(\d+\.?\d*)\s*(GB|MB|TB)', description, re.IGNORECASE)
        if size_match:
            size_val = float(size_match.group(1))
            unit = size_match.group(2).upper()
            if unit == 'TB':
                size = int(size_val * 1024 ** 4)
            elif unit == 'GB':
                size = int(size_val * 1024 ** 3)
            elif unit == 'MB':
                size = int(size_val * 1024 ** 2)
        
        # Extract seeders
        seeders = 0
        seed_match = re.search(r'👤\s*(\d+)', description)
        if seed_match:
            seeders = int(seed_match.group(1))
        
        # Extract source/tracker
        source = 'Comet'
        tracker_match = re.search(r'🔎\s*(\S+)', description)
        if tracker_match:
            source = tracker_match.group(1).strip()
        
        # Use the full description + filename as the title for filtering
        full_title = f'{file_name} {description}'
        
        return ProviderResult(
            title=full_title,
            info_hash=info_hash,
            size=size,
            seeders=seeders,
            source=source,
            file_name=file_name,
            content_type=content_type,
            file_idx=file_idx,
            direct_url=direct_url,
        )
    except Exception as e:
        logger.warning(f'Failed to parse Comet stream: {e}')
        return None


async def search_comet(imdb_id: str, content_type: str = 'movie',
                       season: int = None, episode: int = None) -> List[ProviderResult]:
    """Search Comet for streams by IMDb ID.
    
    Comet already integrates with Real-Debrid and returns direct download URLs.
    
    Args:
        imdb_id: IMDb ID (e.g., 'tt15239678')
        content_type: 'movie' or 'series'
        season: Season number (for series)
        episode: Episode number (for series)
    
    Returns:
        List of ProviderResult objects with direct_url populated
    """
    results = []
    config = _get_comet_config()
    
    if content_type == 'series' and season is not None and episode is not None:
        url = f'{COMET_BASE}/{config}/stream/series/{imdb_id}:{season}:{episode}.json'
    else:
        url = f'{COMET_BASE}/{config}/stream/movie/{imdb_id}.json'
    
    try:
        async with httpx.AsyncClient(timeout=COMET_TIMEOUT) as client:
            logger.info(f'Fetching Comet streams for {imdb_id}')
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()
        
        streams = data.get('streams', [])
        logger.info(f'Comet returned {len(streams)} streams for {imdb_id}')
        
        for stream in streams:
            result = _parse_comet_stream(stream, content_type)
            if result:
                if content_type == 'series':
                    result.season = season
                    result.episode = episode
                results.append(result)
    
    except httpx.TimeoutException:
        logger.error(f'Comet request timed out for {imdb_id}')
    except httpx.HTTPStatusError as e:
        logger.error(f'Comet HTTP error for {imdb_id}: {e.response.status_code}')
    except Exception as e:
        logger.error(f'Comet error for {imdb_id}: {type(e).__name__}: {e}')
    
    return results


def get_mock_results(imdb_id: str, content_type: str = 'movie') -> List[ProviderResult]:
    """Return mock provider results for testing."""
    mock_data = [
        ProviderResult(
            title='Dune.Part.Two.2024.2160p.WEB-DL.x265.10bit.HDR.DDP5.1.Atmos-GROUP',
            info_hash='abc123def456',
            size=int(15.2 * 1024 ** 3),
            seeders=150,
            source='MockProvider',
            file_name='Dune.Part.Two.2024.2160p.WEB-DL.x265.10bit.HDR.DDP5.1.Atmos-GROUP.mkv',
            content_type=content_type,
        ),
        ProviderResult(
            title='Avatar.The.Way.Of.Water.2022.UHD.BluRay.2160p.TrueHD.Atmos.7.1.DV.HEVC-GROUP',
            info_hash='def789ghi012',
            size=int(65.0 * 1024 ** 3),
            seeders=80,
            source='MockProvider',
            file_name='Avatar.The.Way.Of.Water.2022.UHD.BluRay.2160p.TrueHD.Atmos.7.1.DV.HEVC-GROUP.mkv',
            content_type=content_type,
        ),
        # This should be rejected - no Atmos
        ProviderResult(
            title='Movie.Title.2024.2160p.WEB-DL.DDP5.1-GROUP',
            info_hash='jkl345mno678',
            size=int(8.0 * 1024 ** 3),
            seeders=200,
            source='MockProvider',
            file_name='Movie.Title.2024.2160p.WEB-DL.DDP5.1-GROUP.mkv',
            content_type=content_type,
        ),
        # This should be rejected - 1080p
        ProviderResult(
            title='Oppenheimer.2023.1080p.BluRay.x264.DTS-GROUP',
            info_hash='pqr901stu234',
            size=int(12.0 * 1024 ** 3),
            seeders=300,
            source='MockProvider',
            file_name='Oppenheimer.2023.1080p.BluRay.x264.DTS-GROUP.mkv',
            content_type=content_type,
        ),
    ]
    return mock_data


async def search_all_providers(imdb_id: str, content_type: str = 'movie',
                                season: int = None, episode: int = None) -> List[ProviderResult]:
    """Search all configured providers and return combined results."""
    all_results = []
    
    # Comet (real provider - replaces Torrentio)
    try:
        comet_results = await search_comet(imdb_id, content_type, season, episode)
        all_results.extend(comet_results)
    except Exception as e:
        logger.error(f'Provider Comet failed: {type(e).__name__}')
    
    return all_results
