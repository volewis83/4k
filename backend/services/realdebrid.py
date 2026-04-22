"""Real-Debrid API service module.

Handles magnet addition, torrent info inspection, file selection,
and link unrestriction through the Real-Debrid REST API.
"""
import os
import logging
import re
import httpx
from typing import Optional, List, Dict, Any
from utils.filters import is_4k, has_atmos, is_video_file, is_sample, score_release

logger = logging.getLogger(__name__)

RD_BASE = 'https://api.real-debrid.com/rest/1.0'
RD_TIMEOUT = 30  # seconds


def _get_token() -> str:
    """Get Real-Debrid API token from environment."""
    token = os.environ.get('REAL_DEBRID_TOKEN', '')
    if not token:
        raise ValueError('REAL_DEBRID_TOKEN environment variable is not set')
    return token


def _headers() -> dict:
    """Build authorization headers."""
    return {
        'Authorization': f'Bearer {_get_token()}',
        'Content-Type': 'application/x-www-form-urlencoded',
    }


async def check_token() -> dict:
    """Verify the Real-Debrid API token is valid."""
    async with httpx.AsyncClient(timeout=RD_TIMEOUT) as client:
        resp = await client.get(f'{RD_BASE}/user', headers=_headers())
        resp.raise_for_status()
        return resp.json()


async def add_magnet(magnet_link: str) -> dict:
    """Add a magnet link to Real-Debrid.
    
    Returns: {"id": "...", "uri": "..."}
    """
    async with httpx.AsyncClient(timeout=RD_TIMEOUT) as client:
        resp = await client.post(
            f'{RD_BASE}/torrents/addMagnet',
            headers=_headers(),
            data={'magnet': magnet_link},
        )
        resp.raise_for_status()
        return resp.json()


async def get_torrent_info(torrent_id: str) -> dict:
    """Get information about a torrent on Real-Debrid."""
    async with httpx.AsyncClient(timeout=RD_TIMEOUT) as client:
        resp = await client.get(
            f'{RD_BASE}/torrents/info/{torrent_id}',
            headers=_headers(),
        )
        resp.raise_for_status()
        return resp.json()


async def select_files(torrent_id: str, file_ids: str = 'all') -> None:
    """Select files in a torrent for downloading.
    
    Args:
        torrent_id: The torrent ID from Real-Debrid
        file_ids: Comma-separated file IDs or 'all'
    """
    async with httpx.AsyncClient(timeout=RD_TIMEOUT) as client:
        resp = await client.post(
            f'{RD_BASE}/torrents/selectFiles/{torrent_id}',
            headers=_headers(),
            data={'files': file_ids},
        )
        resp.raise_for_status()


async def unrestrict_link(link: str) -> dict:
    """Unrestrict a link through Real-Debrid.
    
    Returns: {"download": "direct_url", "filename": "...", ...}
    """
    async with httpx.AsyncClient(timeout=RD_TIMEOUT) as client:
        resp = await client.post(
            f'{RD_BASE}/unrestrict/link',
            headers=_headers(),
            data={'link': link},
        )
        resp.raise_for_status()
        return resp.json()


async def delete_torrent(torrent_id: str) -> None:
    """Delete a torrent from Real-Debrid."""
    try:
        async with httpx.AsyncClient(timeout=RD_TIMEOUT) as client:
            resp = await client.delete(
                f'{RD_BASE}/torrents/delete/{torrent_id}',
                headers=_headers(),
            )
            resp.raise_for_status()
    except Exception as e:
        logger.warning(f'Failed to delete torrent {torrent_id}: {type(e).__name__}')


def select_best_file(files: List[Dict[str, Any]], target_season: int = None,
                      target_episode: int = None) -> Optional[Dict[str, Any]]:
    """Select the best video file from a torrent's file list.
    
    Rules:
    1. Pick the largest video file that matches 4K + Atmos naming
    2. Prefer remux > bluray > web-dl > dolby vision > hdr > hevc
    3. Ignore samples, extras, featurettes, non-video files
    4. For series, match exact season/episode
    """
    candidates = []
    
    for f in files:
        path = f.get('path', '') or f.get('name', '')
        file_id = f.get('id', 0)
        file_size = f.get('bytes', 0) or f.get('size', 0)
        filename = path.split('/')[-1] if '/' in path else path
        
        # Skip non-video files
        if not is_video_file(filename) and not filename.endswith('.mkv'):
            continue
        
        # Skip samples and extras
        if is_sample(filename):
            continue
        
        # For series, check season/episode match
        if target_season is not None and target_episode is not None:
            from utils.parser import parse_season_episode
            s, e = parse_season_episode(filename)
            if s != target_season or e != target_episode:
                continue
        
        # Check 4K + Atmos in filename or path
        check_str = path  # Use full path for matching
        quality_score = score_release(check_str, size_gb=file_size / (1024**3) if file_size else 0)
        
        candidates.append({
            'id': file_id,
            'path': path,
            'filename': filename,
            'size': file_size,
            'score': quality_score,
        })
    
    if not candidates:
        # Fallback: just pick the largest video file
        video_files = []
        for f in files:
            path = f.get('path', '') or f.get('name', '')
            filename = path.split('/')[-1] if '/' in path else path
            file_size = f.get('bytes', 0) or f.get('size', 0)
            if (is_video_file(filename) or filename.endswith('.mkv')) and not is_sample(filename):
                video_files.append({
                    'id': f.get('id', 0),
                    'path': path,
                    'filename': filename,
                    'size': file_size,
                    'score': 0,
                })
        if video_files:
            return max(video_files, key=lambda x: x['size'])
        return None
    
    # Sort by score (desc), then size (desc)
    candidates.sort(key=lambda x: (x['score'], x['size']), reverse=True)
    return candidates[0]


async def resolve_magnet(info_hash: str, file_idx: int = None,
                          target_season: int = None, target_episode: int = None) -> Optional[str]:
    """Full resolution flow: magnet -> torrent -> select file -> unrestrict -> direct URL.
    
    Args:
        info_hash: The torrent info hash
        file_idx: Specific file index (from Torrentio)
        target_season: For series, target season number
        target_episode: For series, target episode number
    
    Returns:
        Direct download URL or None
    """
    torrent_id = None
    try:
        magnet = f'magnet:?xt=urn:btih:{info_hash}'
        
        # Step 1: Add magnet
        result = await add_magnet(magnet)
        torrent_id = result.get('id')
        if not torrent_id:
            logger.error('No torrent ID returned from addMagnet')
            return None
        
        # Step 2: Get torrent info to see files
        info = await get_torrent_info(torrent_id)
        files = info.get('files', [])
        status = info.get('status', '')
        
        # Step 3: Select files
        if files:
            if file_idx is not None and file_idx < len(files):
                # Use the specific file index from Torrentio
                selected_file = files[file_idx]
                file_id = selected_file.get('id', file_idx + 1)
                await select_files(torrent_id, str(file_id))
            else:
                # Auto-select best file
                best = select_best_file(files, target_season, target_episode)
                if best:
                    await select_files(torrent_id, str(best['id']))
                else:
                    await select_files(torrent_id, 'all')
        else:
            await select_files(torrent_id, 'all')
        
        # Step 4: Wait briefly for processing and re-check info
        import asyncio
        for _ in range(5):
            info = await get_torrent_info(torrent_id)
            status = info.get('status', '')
            links = info.get('links', [])
            
            if status == 'downloaded' and links:
                break
            elif status in ('magnet_error', 'error', 'virus', 'dead'):
                logger.error(f'Torrent status: {status}')
                return None
            
            await asyncio.sleep(1)
        
        # Step 5: Unrestrict the link
        links = info.get('links', [])
        if not links:
            logger.warning(f'No links available for torrent {torrent_id}, status: {status}')
            return None
        
        # Use first link (or the one matching our selected file)
        unrestricted = await unrestrict_link(links[0])
        download_url = unrestricted.get('download', '')
        
        if download_url:
            logger.info(f'Resolved direct URL for {info_hash[:8]}...')
            return download_url
        
        return None
        
    except httpx.HTTPStatusError as e:
        logger.error(f'Real-Debrid HTTP error: {e.response.status_code}')
        return None
    except Exception as e:
        logger.error(f'Real-Debrid resolution error: {type(e).__name__}: {e}')
        return None
    finally:
        # Cleanup: optionally delete torrent to keep account clean
        if torrent_id:
            try:
                await delete_torrent(torrent_id)
            except Exception:
                pass
