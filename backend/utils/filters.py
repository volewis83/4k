"""Filtering utilities for 4K Dolby Atmos stream identification.

Provides reusable helpers to normalize titles, detect 4K resolution,
Dolby Atmos audio, reject low-quality sources, and score releases.
"""
import re

# --- Regex Patterns ---

# 4K resolution patterns
_RE_4K = re.compile(r'(2160p|\b4k\b|uhd)', re.IGNORECASE)

# Dolby Atmos audio patterns (various common naming conventions)
_RE_ATMOS = re.compile(
    r'('
    r'truehd[ ._\-]*atmos'
    r'|ddp(?:5[._ \-]?1|7[._ \-]?1)?[ ._\-]*atmos'
    r'|eac3[ ._\-]*atmos'
    r'|dd\+[ ._\-]*atmos'
    r'|\batmos\b'
    r')',
    re.IGNORECASE
)

# Rejected quality patterns
_RE_REJECTED = re.compile(
    r'(\bcam\b|\bhdcam\b|\bts\b|\btc\b|\b720p\b|\b1080p\b|hdrip|xvid|\bscr\b|\bhdts\b)',
    re.IGNORECASE
)

# Video file extensions
_RE_VIDEO_EXT = re.compile(
    r'\.(mkv|mp4|avi|mov|wmv|flv|m4v|ts|m2ts)$',
    re.IGNORECASE
)

# Sample/extras patterns to skip
_RE_SAMPLE = re.compile(
    r'(\bsample\b|\bextra[s]?\b|\bfeaturette[s]?\b|\bbonus\b|\btrailer\b|\binterview\b)',
    re.IGNORECASE
)

# Quality scoring patterns
_RE_DOLBY_VISION = re.compile(r'(\bdv\b|dolby[ ._\-]?vision|\bdovi\b)', re.IGNORECASE)
_RE_HDR = re.compile(r'(\bhdr\b|hdr10\+?|\bhdr10plus\b)', re.IGNORECASE)
_RE_REMUX = re.compile(r'\bremux\b', re.IGNORECASE)
_RE_BLURAY = re.compile(r'(\bbluray\b|\bblu[ ._\-]?ray\b|\bbdrip\b)', re.IGNORECASE)
_RE_WEBDL = re.compile(r'(\bweb[ ._\-]?dl\b|\bwebdl\b)', re.IGNORECASE)
_RE_HEVC = re.compile(r'(\bhevc\b|\bx265\b|\bh\.?265\b)', re.IGNORECASE)
_RE_TRUEHD = re.compile(r'\btruehd\b', re.IGNORECASE)
_RE_WEBRIP = re.compile(r'\bwebrip\b', re.IGNORECASE)


def normalize_title(title: str) -> str:
    """Normalize a release title to lowercase for consistent matching."""
    if not title:
        return ''
    return title.lower().strip()


def is_4k(title: str) -> bool:
    """Check if the title indicates 4K / UHD resolution."""
    return bool(_RE_4K.search(title))


def has_atmos(title: str) -> bool:
    """Check if the title indicates Dolby Atmos audio."""
    return bool(_RE_ATMOS.search(title))


def is_rejected_quality(title: str) -> bool:
    """Check if the title contains patterns indicating poor quality."""
    return bool(_RE_REJECTED.search(title))


def is_video_file(filename: str) -> bool:
    """Check if a filename has a video file extension."""
    return bool(_RE_VIDEO_EXT.search(filename))


def is_sample(filename: str) -> bool:
    """Check if a filename looks like a sample, extra, or featurette."""
    return bool(_RE_SAMPLE.search(filename))


def passes_quality_filter(title: str) -> bool:
    """Full quality filter: must be 4K, have Atmos, and not rejected quality."""
    return is_4k(title) and has_atmos(title) and not is_rejected_quality(title)


def score_release(title: str, size_gb: float = 0, seeders: int = 0) -> int:
    """Score a release for quality ranking. Higher is better.
    
    Weights:
    - Atmos: +100 (required, but still scored)
    - 4K/UHD: +100 (required, but still scored)
    - Dolby Vision: +50
    - HDR/HDR10+: +40
    - REMUX: +35
    - BluRay: +30
    - WEB-DL: +25
    - HEVC/x265: +20
    - TrueHD: +15
    - Size bonus: up to +20 (larger is better for quality, cap at 80GB)
    - Seeder bonus: up to +10
    """
    score = 0
    
    if has_atmos(title):
        score += 100
    if is_4k(title):
        score += 100
    if _RE_DOLBY_VISION.search(title):
        score += 50
    if _RE_HDR.search(title):
        score += 40
    if _RE_REMUX.search(title):
        score += 35
    if _RE_BLURAY.search(title):
        score += 30
    if _RE_WEBDL.search(title):
        score += 25
    if _RE_HEVC.search(title):
        score += 20
    if _RE_TRUEHD.search(title):
        score += 15
    if _RE_WEBRIP.search(title):
        score += 10
    
    # Size bonus: larger files generally mean better quality
    if size_gb > 0:
        size_score = min(size_gb / 80.0, 1.0) * 20
        score += int(size_score)
    
    # Seeder bonus
    if seeders > 0:
        seeder_score = min(seeders / 100.0, 1.0) * 10
        score += int(seeder_score)
    
    return score


def get_quality_tags(title: str) -> list:
    """Extract quality tags from a title for display purposes."""
    tags = []
    if _RE_DOLBY_VISION.search(title):
        tags.append('DV')
    if _RE_HDR.search(title):
        tags.append('HDR')
    if _RE_REMUX.search(title):
        tags.append('REMUX')
    if _RE_BLURAY.search(title):
        tags.append('BluRay')
    if _RE_WEBDL.search(title):
        tags.append('WEB-DL')
    if _RE_WEBRIP.search(title):
        tags.append('WEBRip')
    if _RE_HEVC.search(title):
        tags.append('HEVC')
    if _RE_TRUEHD.search(title):
        tags.append('TrueHD')
    if has_atmos(title):
        tags.append('Atmos')
    if is_4k(title):
        tags.append('4K')
    return tags


def format_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    if size_bytes <= 0:
        return 'Unknown'
    gb = size_bytes / (1024 ** 3)
    if gb >= 1:
        return f'{gb:.1f} GB'
    mb = size_bytes / (1024 ** 2)
    return f'{mb:.0f} MB'
