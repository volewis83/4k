"""Parser utilities for Stremio IDs and torrent title parsing."""
import re
from typing import Optional, Tuple


def parse_stremio_id(stremio_id: str) -> dict:
    """Parse a Stremio ID into components.
    
    Movie: "tt1234567" -> {"imdb_id": "tt1234567", "type": "movie"}
    Series: "tt1234567:1:2" -> {"imdb_id": "tt1234567", "type": "series", "season": 1, "episode": 2}
    """
    parts = stremio_id.split(':')
    result = {
        'imdb_id': parts[0],
        'type': 'movie',
        'season': None,
        'episode': None,
    }
    
    if len(parts) >= 3:
        result['type'] = 'series'
        try:
            result['season'] = int(parts[1])
            result['episode'] = int(parts[2])
        except (ValueError, IndexError):
            pass
    
    return result


def parse_season_episode(filename: str) -> Tuple[Optional[int], Optional[int]]:
    """Extract season and episode numbers from a filename.
    
    Supports patterns like:
    - S01E02
    - S1E2  
    - Season 1 Episode 2
    - 1x02
    """
    # S01E02 pattern (most common)
    match = re.search(r'S(\d{1,2})E(\d{1,3})', filename, re.IGNORECASE)
    if match:
        return int(match.group(1)), int(match.group(2))
    
    # 1x02 pattern
    match = re.search(r'(\d{1,2})x(\d{1,3})', filename, re.IGNORECASE)
    if match:
        return int(match.group(1)), int(match.group(2))
    
    # Season X Episode Y
    match = re.search(r'Season\s*(\d+)\s*Episode\s*(\d+)', filename, re.IGNORECASE)
    if match:
        return int(match.group(1)), int(match.group(2))
    
    return None, None


def extract_title_info(raw_title: str) -> dict:
    """Extract structured information from a torrent title."""
    info = {
        'raw': raw_title,
        'resolution': None,
        'audio': [],
        'source': None,
        'codec': None,
        'hdr': None,
    }
    
    # Resolution
    if re.search(r'2160p', raw_title, re.IGNORECASE):
        info['resolution'] = '2160p'
    elif re.search(r'\b4k\b', raw_title, re.IGNORECASE):
        info['resolution'] = '4K'
    elif re.search(r'\buhd\b', raw_title, re.IGNORECASE):
        info['resolution'] = 'UHD'
    
    # Audio
    if re.search(r'truehd', raw_title, re.IGNORECASE):
        info['audio'].append('TrueHD')
    if re.search(r'atmos', raw_title, re.IGNORECASE):
        info['audio'].append('Atmos')
    if re.search(r'ddp|dd\+|eac3', raw_title, re.IGNORECASE):
        info['audio'].append('DDP')
    if re.search(r'dts', raw_title, re.IGNORECASE):
        info['audio'].append('DTS')
    
    # Source
    if re.search(r'\bremux\b', raw_title, re.IGNORECASE):
        info['source'] = 'REMUX'
    elif re.search(r'\bblu[ ._-]?ray\b|\bbluray\b', raw_title, re.IGNORECASE):
        info['source'] = 'BluRay'
    elif re.search(r'web[ ._-]?dl', raw_title, re.IGNORECASE):
        info['source'] = 'WEB-DL'
    elif re.search(r'\bwebrip\b', raw_title, re.IGNORECASE):
        info['source'] = 'WEBRip'
    
    # Codec
    if re.search(r'\bhevc\b|\bx265\b|\bh\.?265\b', raw_title, re.IGNORECASE):
        info['codec'] = 'HEVC'
    elif re.search(r'\bx264\b|\bh\.?264\b', raw_title, re.IGNORECASE):
        info['codec'] = 'x264'
    
    # HDR
    if re.search(r'dolby[ ._-]?vision|\bdv\b|\bdovi\b', raw_title, re.IGNORECASE):
        info['hdr'] = 'Dolby Vision'
    elif re.search(r'hdr10\+|hdr10plus', raw_title, re.IGNORECASE):
        info['hdr'] = 'HDR10+'
    elif re.search(r'\bhdr\b', raw_title, re.IGNORECASE):
        info['hdr'] = 'HDR'
    
    return info


def build_stream_title(title_info: dict, source_name: str = '') -> str:
    """Build a concise Stremio stream title from parsed info.
    
    Example: "4K Dolby Atmos \u2022 Real-Debrid \u2022 WEB-DL"
    """
    parts = []
    
    if title_info.get('resolution'):
        parts.append(title_info['resolution'])
    
    audio_str = ' '.join(title_info.get('audio', []))
    if audio_str:
        parts.append(audio_str)
    
    parts.append('Real-Debrid')
    
    if title_info.get('source'):
        parts.append(title_info['source'])
    
    if title_info.get('hdr'):
        parts.append(title_info['hdr'])
    
    return ' \u2022 '.join(parts)
