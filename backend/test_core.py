"""Core POC Test Script - Tests all critical components:
1. Filter utilities (is4k, hasAtmos, isRejectedQuality, scoreRelease)
2. Parser utilities (Stremio ID parsing, season/episode extraction)
3. Torrentio provider integration (live API call)
4. Real-Debrid API integration (token validation)
"""
import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, '/app/backend')

from utils.filters import (
    is_4k, has_atmos, is_rejected_quality, passes_quality_filter,
    score_release, normalize_title, get_quality_tags, format_size
)
from utils.parser import parse_stremio_id, parse_season_episode, extract_title_info
from services.providers import search_torrentio, get_mock_results, ProviderResult
from services.realdebrid import check_token

# Load env
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')

PASS = 0
FAIL = 0


def test(name, condition, detail=''):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f'  ✅ {name}')
    else:
        FAIL += 1
        print(f'  ❌ {name} {detail}')


def test_filters():
    print('\n=== FILTER TESTS ===')
    
    # --- Must ACCEPT ---
    accept_cases = [
        'Dune.Part.Two.2024.2160p.WEB-DL.x265.10bit.HDR.DDP5.1.Atmos',
        'Avatar.The.Way.Of.Water.2022.UHD.BluRay.2160p.TrueHD.Atmos.7.1.DV.HEVC',
        'Top.Gun.Maverick.2022.2160p.WEB-DL.DDP5.1.Atmos',
        'Movie.2024.2160p.REMUX.BluRay.TrueHD.Atmos.7.1.HEVC',
        'Show.S01E01.4K.WEB-DL.DDP5.1.Atmos.x265',
        'Film.2024.2160p.WEB-DL.EAC3.Atmos',
        'Movie.2024.UHD.BluRay.DDP7.1.Atmos.HEVC',
        'Title.2024.2160p.BluRay.TrueHD-Atmos.7.1.DV.HEVC',
        'Movie.2024.2160p.DDP5 1.Atmos.WEB-DL',
    ]
    
    print('\n  -- Must Accept (4K + Atmos) --')
    for title in accept_cases:
        is4k = is_4k(title)
        atmos = has_atmos(title)
        rejected = is_rejected_quality(title)
        passes = passes_quality_filter(title)
        test(f'Accept: {title[:60]}...', passes,
             f'(4K={is4k}, Atmos={atmos}, Rejected={rejected})')
    
    # --- Must REJECT ---
    reject_cases = [
        ('Oppenheimer.2023.1080p.BluRay.x264.DTS', '1080p, no Atmos'),
        ('Some.Movie.2024.720p.WEBRip', '720p, no Atmos'),
        ('Movie.Title.2024.2160p.WEB-DL.DDP5.1', '4K but no Atmos'),
        ('Movie.2024.CAM.2160p.Atmos', 'CAM quality'),
        ('Movie.2024.TS.2160p.DDP5.1.Atmos', 'TS quality'),
        ('Film.2024.1080p.WEB-DL.DDP5.1.Atmos', '1080p rejected'),
        ('Movie.2024.720p.BluRay.Atmos', '720p rejected'),
        ('Movie.2024.2160p.HDTS.Atmos', 'HDTS rejected'),
    ]
    
    print('\n  -- Must Reject --')
    for title, reason in reject_cases:
        passes = passes_quality_filter(title)
        test(f'Reject ({reason}): {title[:50]}...', not passes,
             f'(WRONGLY ACCEPTED!)')
    
    # --- Special edge case: "Movie.Title.2024.2160p.WEB-DL.DDP5.1" ---
    print('\n  -- Edge Case: 4K without Atmos --')
    title_no_atmos = 'Movie.Title.2024.2160p.WEB-DL.DDP5.1'
    test(f'4K but no Atmos should be rejected', not passes_quality_filter(title_no_atmos),
         f'(is4k={is_4k(title_no_atmos)}, atmos={has_atmos(title_no_atmos)})')


def test_score():
    print('\n=== SCORE TESTS ===')
    
    remux = 'Movie.2024.2160p.REMUX.BluRay.TrueHD.Atmos.7.1.DV.HEVC'
    webdl = 'Movie.2024.2160p.WEB-DL.DDP5.1.Atmos'
    bluray = 'Movie.2024.2160p.BluRay.TrueHD.Atmos.HEVC'
    
    score_remux = score_release(remux, size_gb=65)
    score_webdl = score_release(webdl, size_gb=15)
    score_bluray = score_release(bluray, size_gb=40)
    
    print(f'  REMUX score: {score_remux}')
    print(f'  BluRay score: {score_bluray}')
    print(f'  WEB-DL score: {score_webdl}')
    
    test('REMUX scores higher than WEB-DL', score_remux > score_webdl)
    test('REMUX scores higher than BluRay', score_remux > score_bluray)
    test('BluRay scores higher than WEB-DL', score_bluray > score_webdl)


def test_parser():
    print('\n=== PARSER TESTS ===')
    
    # Stremio ID parsing
    movie_id = parse_stremio_id('tt15239678')
    test('Movie ID parsed', movie_id['imdb_id'] == 'tt15239678' and movie_id['type'] == 'movie')
    
    series_id = parse_stremio_id('tt0944947:3:5')
    test('Series ID parsed', 
         series_id['imdb_id'] == 'tt0944947' and series_id['season'] == 3 and series_id['episode'] == 5)
    
    # Season/Episode extraction
    s, e = parse_season_episode('Show.S01E02.2160p.WEB-DL.Atmos.mkv')
    test('S01E02 parsed', s == 1 and e == 2, f'(got S{s}E{e})')
    
    s, e = parse_season_episode('Show.1x05.UHD.mkv')
    test('1x05 parsed', s == 1 and e == 5, f'(got S{s}E{e})')
    
    # Title info extraction
    info = extract_title_info('Dune.Part.Two.2024.2160p.WEB-DL.x265.10bit.HDR.DDP5.1.Atmos')
    test('Resolution detected', info['resolution'] == '2160p')
    test('Audio detected', 'Atmos' in info['audio'])
    test('Source detected', info['source'] == 'WEB-DL')
    test('HDR detected', info['hdr'] == 'HDR')
    test('Codec detected', info['codec'] == 'HEVC')


def test_quality_tags():
    print('\n=== QUALITY TAGS TESTS ===')
    
    tags = get_quality_tags('Movie.2024.2160p.REMUX.BluRay.TrueHD.Atmos.DV.HDR.HEVC')
    test('DV tag present', 'DV' in tags)
    test('HDR tag present', 'HDR' in tags)
    test('REMUX tag present', 'REMUX' in tags)
    test('Atmos tag present', 'Atmos' in tags)
    test('4K tag present', '4K' in tags)
    
    # Format size
    test('Format 15GB', '15.0 GB' in format_size(int(15 * 1024**3)))
    test('Format 500MB', '500 MB' in format_size(int(500 * 1024**2)))


async def test_torrentio():
    print('\n=== TORRENTIO API TESTS ===')
    
    # Test with a known movie (Dune Part Two - tt15239678)
    results = await search_torrentio('tt15239678', 'movie')
    test('Torrentio returns results', len(results) > 0, f'(got {len(results)} results)')
    
    if results:
        # Check result structure
        r = results[0]
        test('Result has title', bool(r.title))
        test('Result has info_hash', bool(r.info_hash))
        test('Result has source', bool(r.source))
        
        # Check if any results pass our filter
        passing = [r for r in results if passes_quality_filter(r.title) or passes_quality_filter(r.file_name)]
        print(f'  ℹ️  {len(passing)}/{len(results)} results pass 4K+Atmos filter')
        
        # Show some sample titles
        print(f'\n  Sample results (first 5):')
        for r in results[:5]:
            passes = passes_quality_filter(r.title) or passes_quality_filter(r.file_name)
            status = '✅' if passes else '❌'
            print(f'    {status} {r.title[:80]}')
    
    # Test series
    print('\n  -- Series Test (Breaking Bad S01E01) --')
    series_results = await search_torrentio('tt0903747', 'series', season=1, episode=1)
    test('Torrentio series returns results', len(series_results) > 0, f'(got {len(series_results)})')


async def test_realdebrid():
    print('\n=== REAL-DEBRID API TESTS ===')
    
    token = os.environ.get('REAL_DEBRID_TOKEN', '')
    test('REAL_DEBRID_TOKEN is set', bool(token), '(missing in .env)')
    
    if not token:
        print('  ⚠️  Skipping Real-Debrid tests - no token')
        return
    
    try:
        user = await check_token()
        test('Token is valid', bool(user.get('username')),
             f'(username: {user.get("username", "N/A")})')
        test('Account type', bool(user.get('type')),
             f'(type: {user.get("type", "N/A")})')
        
        premium = user.get('premium', 0)
        test('Premium status', premium > 0,
             f'(premium until: {user.get("expiration", "N/A")})')
        
        print(f'  ℹ️  Account: {user.get("username")} | Type: {user.get("type")} | Points: {user.get("points", 0)}')
    except Exception as e:
        test(f'Token validation', False, f'(Error: {e})')


async def main():
    global PASS, FAIL
    
    print('=' * 60)
    print('  STREMIO 4K ATMOS ADD-ON - CORE POC TESTS')
    print('=' * 60)
    
    # Sync tests
    test_filters()
    test_score()
    test_parser()
    test_quality_tags()
    
    # Async tests
    await test_torrentio()
    await test_realdebrid()
    
    # Summary
    total = PASS + FAIL
    print('\n' + '=' * 60)
    print(f'  RESULTS: {PASS}/{total} passed, {FAIL} failed')
    print('=' * 60)
    
    if FAIL > 0:
        print('\n  ⚠️  Some tests failed! Fix before proceeding.')
        return 1
    else:
        print('\n  🎉 All tests passed! Core is ready.')
        return 0


if __name__ == '__main__':
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
