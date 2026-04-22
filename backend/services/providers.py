"""Torrent/stream provider abstraction.

Implements a provider interface with Torrentio as the real provider
and a mock provider for testing.
"""
import logging
import re
import httpx
from typing import List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

TORRENTIO_BASE = 'https://torrentio.strem.fun'
TORRENTIO_TIMEOUT = 15  # seconds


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


def _parse_torrentio_title(raw_title: str) -> dict:
    """Parse a Torrentio stream title line for metadata.
    
    Torrentio format is typically:
    "[source] title\n size | seeders"
    """
    info = {
        'source': '',
        'title': raw_title,
        'size': 0,
        'seeders': 0,
    }
    
    lines = raw_title.split('\n')
    if lines:
        first_line = lines[0].strip()
        # Extract source in brackets
        bracket_match = re.match(r'\[?([^\]]+)\]?\s*(.*)', first_line)
        if bracket_match:
            info['source'] = bracket_match.group(1).strip()
            info['title'] = bracket_match.group(2).strip() or first_line
    
    if len(lines) > 1:
        meta_line = lines[-1].strip()
        # Parse size like "15.2 GB" or "4.5GB" 
        size_match = re.search(r'(\d+\.?\d*)\s*(GB|MB|TB)', meta_line, re.IGNORECASE)
        if size_match:
            size_val = float(size_match.group(1))
            unit = size_match.group(2).upper()
            if unit == 'TB':
                info['size'] = int(size_val * 1024 ** 4)
            elif unit == 'GB':
                info['size'] = int(size_val * 1024 ** 3)
            elif unit == 'MB':
                info['size'] = int(size_val * 1024 ** 2)
        
        # Parse seeders
        seed_match = re.search(r'(\d+)\s*(?:seeders?|seeds?|👤)', meta_line, re.IGNORECASE)
        if seed_match:
            info['seeders'] = int(seed_match.group(1))
    
    return info


def _parse_torrentio_stream(stream: dict, content_type: str = 'movie') -> Optional[ProviderResult]:
    """Parse a single Torrentio stream object into a ProviderResult."""
    try:
        raw_title = stream.get('title', '') or stream.get('name', '')
        info_hash = stream.get('infoHash', '')
        file_idx = stream.get('fileIdx')
        behavior_hints = stream.get('behaviorHints', {})
        
        parsed = _parse_torrentio_title(raw_title)
        
        # Build filename from the title or behaviorHints
        file_name = behavior_hints.get('filename', '') or parsed['title']
        
        return ProviderResult(
            title=parsed['title'] or raw_title,
            info_hash=info_hash,
            size=parsed['size'],
            seeders=parsed['seeders'],
            source=parsed['source'] or 'Torrentio',
            file_name=file_name,
            content_type=content_type,
            file_idx=file_idx,
        )
    except Exception as e:
        logger.warning(f'Failed to parse Torrentio stream: {e}')
        return None


async def search_torrentio(imdb_id: str, content_type: str = 'movie',
                            season: int = None, episode: int = None) -> List[ProviderResult]:
    """Search Torrentio for streams by IMDb ID.
    
    Args:
        imdb_id: IMDb ID (e.g., 'tt15239678')
        content_type: 'movie' or 'series'
        season: Season number (for series)
        episode: Episode number (for series)
    
    Returns:
        List of ProviderResult objects
    """
    results = []
    
    if content_type == 'series' and season is not None and episode is not None:
        url = f'{TORRENTIO_BASE}/stream/series/{imdb_id}:{season}:{episode}.json'
    else:
        url = f'{TORRENTIO_BASE}/stream/movie/{imdb_id}.json'
    
    try:
        async with httpx.AsyncClient(timeout=TORRENTIO_TIMEOUT) as client:
            logger.info(f'Fetching Torrentio: {url}')
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()
        
        streams = data.get('streams', [])
        logger.info(f'Torrentio returned {len(streams)} streams for {imdb_id}')
        
        for stream in streams:
            result = _parse_torrentio_stream(stream, content_type)
            if result:
                if content_type == 'series':
                    result.season = season
                    result.episode = episode
                results.append(result)
    
    except httpx.TimeoutException:
        logger.error(f'Torrentio request timed out for {imdb_id}')
    except httpx.HTTPStatusError as e:
        logger.error(f'Torrentio HTTP error for {imdb_id}: {e.response.status_code}')
    except Exception as e:
        logger.error(f'Torrentio error for {imdb_id}: {type(e).__name__}: {e}')
    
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
    
    # Torrentio (real provider)
    try:
        torrentio_results = await search_torrentio(imdb_id, content_type, season, episode)
        all_results.extend(torrentio_results)
    except Exception as e:
        logger.error(f'Provider Torrentio failed: {type(e).__name__}')
    
    return all_results
