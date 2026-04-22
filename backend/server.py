from fastapi import FastAPI, APIRouter, Request, Response
from fastapi.responses import JSONResponse, HTMLResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from typing import List, Optional
import asyncio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'atmos4k_db')]

# Create the main app
app = FastAPI(title='Atmos 4K Only - Stremio Add-on')

# Create a router with the /api prefix
api_router = APIRouter(prefix='/api')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import services
from services.providers import search_all_providers, search_comet
from services.realdebrid import check_token, resolve_magnet
from services.cache import stream_cache
from utils.filters import passes_quality_filter, score_release, get_quality_tags, format_size, has_atmos, is_4k
from utils.parser import parse_stremio_id, extract_title_info, build_stream_title, parse_season_episode

# ============ STREMIO MANIFEST ============

MANIFEST = {
    'id': 'com.emergent.atmos4k',
    'version': '1.0.0',
    'name': 'Atmos 4K Only',
    'description': 'Stremio add-on that returns only 4K Dolby Atmos movie and TV streams through Real-Debrid',
    'logo': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=256&h=256&fit=crop&crop=center',
    'background': 'https://images.pexels.com/photos/7991127/pexels-photo-7991127.jpeg?auto=compress&cs=tinysrgb&w=1280',
    'resources': ['catalog', 'stream'],
    'types': ['movie', 'series'],
    'idPrefixes': ['tt'],
    'catalogs': [
        {
            'type': 'movie',
            'id': 'atmos4k-movies',
            'name': '4K Atmos Movies',
        },
        {
            'type': 'series',
            'id': 'atmos4k-series',
            'name': '4K Atmos Series',
        },
    ],
    'behaviorHints': {
        'configurable': False,
        'configurationRequired': False,
    },
}

# ============ CURATED 4K ATMOS CATALOG ============
# Popular movies and series known to have 4K Dolby Atmos releases

CATALOG_MOVIES = [
    {'id': 'tt15239678', 'type': 'movie', 'name': 'Dune: Part Two', 'poster': 'https://image.tmdb.org/t/p/w500/8b8R8l88Qje9dn9OE8PY05Nez7S.jpg', 'description': '2024 • 4K Dolby Atmos • Sci-Fi/Adventure', 'releaseInfo': '2024', 'imdbRating': '8.5'},
    {'id': 'tt1517268', 'type': 'movie', 'name': 'Barbie', 'poster': 'https://image.tmdb.org/t/p/w500/iuFNMS8U5cb6xfzi51Dbkovj7vM.jpg', 'description': '2023 • 4K Dolby Atmos • Comedy/Fantasy', 'releaseInfo': '2023', 'imdbRating': '6.8'},
    {'id': 'tt15398776', 'type': 'movie', 'name': 'Oppenheimer', 'poster': 'https://image.tmdb.org/t/p/w500/8Gxv8gSFCU0XGDykEGv7zR1n2ua.jpg', 'description': '2023 • 4K Dolby Atmos • Drama/History', 'releaseInfo': '2023', 'imdbRating': '8.3'},
    {'id': 'tt6263850', 'type': 'movie', 'name': 'Gladiator II', 'poster': 'https://image.tmdb.org/t/p/w500/2cxhvwyEwRlysAmRH4iodkvo0z5.jpg', 'description': '2024 • 4K Dolby Atmos • Action/Drama', 'releaseInfo': '2024', 'imdbRating': '6.7'},
    {'id': 'tt1745960', 'type': 'movie', 'name': 'Top Gun: Maverick', 'poster': 'https://image.tmdb.org/t/p/w500/62HCnUTziyWcpDaBO2i1DG3ULjq.jpg', 'description': '2022 • 4K Dolby Atmos • Action/Drama', 'releaseInfo': '2022', 'imdbRating': '8.2'},
    {'id': 'tt1630029', 'type': 'movie', 'name': 'Avatar: The Way of Water', 'poster': 'https://image.tmdb.org/t/p/w500/t6HIqrRAclMCA60NsSmeqe9RmNV.jpg', 'description': '2022 • 4K Dolby Atmos • Sci-Fi/Adventure', 'releaseInfo': '2022', 'imdbRating': '7.5'},
    {'id': 'tt6718170', 'type': 'movie', 'name': 'The Super Mario Bros. Movie', 'poster': 'https://image.tmdb.org/t/p/w500/qNBAXBIQlnOThrVvA6mA2B5ggV6.jpg', 'description': '2023 • 4K Dolby Atmos • Animation/Adventure', 'releaseInfo': '2023', 'imdbRating': '7.0'},
    {'id': 'tt9362722', 'type': 'movie', 'name': 'Spider-Man: Across the Spider-Verse', 'poster': 'https://image.tmdb.org/t/p/w500/8Vt6mWEReuy4Of61Lnj5Xj704m8.jpg', 'description': '2023 • 4K Dolby Atmos • Animation/Action', 'releaseInfo': '2023', 'imdbRating': '8.6'},
    {'id': 'tt10366206', 'type': 'movie', 'name': 'John Wick: Chapter 4', 'poster': 'https://image.tmdb.org/t/p/w500/vZloFAK7NmvMGKE7LsyaFJp0L1c.jpg', 'description': '2023 • 4K Dolby Atmos • Action/Thriller', 'releaseInfo': '2023', 'imdbRating': '7.7'},
    {'id': 'tt11389872', 'type': 'movie', 'name': 'The Batman', 'poster': 'https://image.tmdb.org/t/p/w500/74xTEgt7R36Fpooo50r9T25onhq.jpg', 'description': '2022 • 4K Dolby Atmos • Action/Crime', 'releaseInfo': '2022', 'imdbRating': '7.8'},
    {'id': 'tt4154796', 'type': 'movie', 'name': 'Avengers: Endgame', 'poster': 'https://image.tmdb.org/t/p/w500/or06FN3Dka5tukK1e9sl16pB3iy.jpg', 'description': '2019 • 4K Dolby Atmos • Action/Sci-Fi', 'releaseInfo': '2019', 'imdbRating': '8.4'},
    {'id': 'tt6791350', 'type': 'movie', 'name': 'Guardians of the Galaxy Vol. 3', 'poster': 'https://image.tmdb.org/t/p/w500/r2J02Z2OpNTctfOSN1Ydgii51I3.jpg', 'description': '2023 • 4K Dolby Atmos • Action/Adventure', 'releaseInfo': '2023', 'imdbRating': '7.9'},
    {'id': 'tt13623148', 'type': 'movie', 'name': 'The Menu', 'poster': 'https://image.tmdb.org/t/p/w500/v31MsWhF9WFh7Qooq6xSBbkJhyY.jpg', 'description': '2022 • 4K Dolby Atmos • Horror/Comedy', 'releaseInfo': '2022', 'imdbRating': '7.2'},
    {'id': 'tt14998742', 'type': 'movie', 'name': 'Challengers', 'poster': 'https://image.tmdb.org/t/p/w500/H6vke7zGiuLsz4v4RPjRgcbqKFE.jpg', 'description': '2024 • 4K Dolby Atmos • Drama/Sport', 'releaseInfo': '2024', 'imdbRating': '7.5'},
    {'id': 'tt5433140', 'type': 'movie', 'name': 'Fast X', 'poster': 'https://image.tmdb.org/t/p/w500/fiVW06jE7z9YnO4trhaMEdclSiC.jpg', 'description': '2023 • 4K Dolby Atmos • Action/Adventure', 'releaseInfo': '2023', 'imdbRating': '5.8'},
    {'id': 'tt9603212', 'type': 'movie', 'name': 'Mission: Impossible - Dead Reckoning', 'poster': 'https://image.tmdb.org/t/p/w500/NNxYkU70HPurnNCSiCjYAmacwm.jpg', 'description': '2023 • 4K Dolby Atmos • Action/Thriller', 'releaseInfo': '2023', 'imdbRating': '7.7'},
    {'id': 'tt11564570', 'type': 'movie', 'name': 'Knives Out: Glass Onion', 'poster': 'https://image.tmdb.org/t/p/w500/vDGr1YdrlfbU9wxTOdpf3zChmv9.jpg', 'description': '2022 • 4K Dolby Atmos • Mystery/Comedy', 'releaseInfo': '2022', 'imdbRating': '7.1'},
    {'id': 'tt4154756', 'type': 'movie', 'name': 'Avengers: Infinity War', 'poster': 'https://image.tmdb.org/t/p/w500/7WsyChQLEftFiDhRkZRiTXEFXQ6.jpg', 'description': '2018 • 4K Dolby Atmos • Action/Sci-Fi', 'releaseInfo': '2018', 'imdbRating': '8.4'},
    {'id': 'tt1160419', 'type': 'movie', 'name': 'Dune', 'poster': 'https://image.tmdb.org/t/p/w500/d5NXSklXo0qyIYkgV94XAgMIckC.jpg', 'description': '2021 • 4K Dolby Atmos • Sci-Fi/Adventure', 'releaseInfo': '2021', 'imdbRating': '8.0'},
    {'id': 'tt1392190', 'type': 'movie', 'name': 'Mad Max: Fury Road', 'poster': 'https://image.tmdb.org/t/p/w500/hA2ple9q4qnwxp3hKVNhroipsir.jpg', 'description': '2015 • 4K Dolby Atmos • Action/Sci-Fi', 'releaseInfo': '2015', 'imdbRating': '8.1'},
]

CATALOG_SERIES = [
    {'id': 'tt0944947', 'type': 'series', 'name': 'Game of Thrones', 'poster': 'https://image.tmdb.org/t/p/w500/1XS1oqL89opfnbLl8WnZY1O1uJx.jpg', 'description': '2011-2019 • 4K Dolby Atmos • Fantasy/Drama', 'releaseInfo': '2011-2019', 'imdbRating': '9.2'},
    {'id': 'tt11198330', 'type': 'series', 'name': 'House of the Dragon', 'poster': 'https://image.tmdb.org/t/p/w500/z2yahl2uefxDCl0nogcRBstwruJ.jpg', 'description': '2022- • 4K Dolby Atmos • Fantasy/Drama', 'releaseInfo': '2022-', 'imdbRating': '8.4'},
    {'id': 'tt7631058', 'type': 'series', 'name': 'The Rings of Power', 'poster': 'https://image.tmdb.org/t/p/w500/mYLOqiStMxDK3fYZFirgrMFTanuB.jpg', 'description': '2022- • 4K Dolby Atmos • Fantasy/Adventure', 'releaseInfo': '2022-', 'imdbRating': '6.9'},
    {'id': 'tt13406094', 'type': 'series', 'name': 'The Last of Us', 'poster': 'https://image.tmdb.org/t/p/w500/uKvVjHNqB5VmOrdxqAt2F7J78ED.jpg', 'description': '2023- • 4K Dolby Atmos • Drama/Horror', 'releaseInfo': '2023-', 'imdbRating': '8.8'},
    {'id': 'tt2861424', 'type': 'series', 'name': 'Rick and Morty', 'poster': 'https://image.tmdb.org/t/p/w500/gdIrmf2DdY5mgN6ycVP0XlzKzbE.jpg', 'description': '2013- • 4K Dolby Atmos • Animation/Comedy', 'releaseInfo': '2013-', 'imdbRating': '9.1'},
    {'id': 'tt1190634', 'type': 'series', 'name': 'The Boys', 'poster': 'https://image.tmdb.org/t/p/w500/2zmTngn1tYC1AvfnrFLhxeD82wo.jpg', 'description': '2019- • 4K Dolby Atmos • Action/Drama', 'releaseInfo': '2019-', 'imdbRating': '8.7'},
    {'id': 'tt11280740', 'type': 'series', 'name': 'Severance', 'poster': 'https://image.tmdb.org/t/p/w500/lFf6LLrQjYFKnFbKRijMBiHyKH0.jpg', 'description': '2022- • 4K Dolby Atmos • Thriller/Sci-Fi', 'releaseInfo': '2022-', 'imdbRating': '8.7'},
    {'id': 'tt2442560', 'type': 'series', 'name': 'Peaky Blinders', 'poster': 'https://image.tmdb.org/t/p/w500/vUUqzWa2LnHIVqkaKVlVGkVcZIW.jpg', 'description': '2013-2022 • 4K Dolby Atmos • Crime/Drama', 'releaseInfo': '2013-2022', 'imdbRating': '8.8'},
    {'id': 'tt15384396', 'type': 'series', 'name': 'Shogun', 'poster': 'https://image.tmdb.org/t/p/w500/7O4iVfOMQmdCSxhOg1WnzG1AgmX.jpg', 'description': '2024 • 4K Dolby Atmos • Drama/History', 'releaseInfo': '2024', 'imdbRating': '8.7'},
    {'id': 'tt2306299', 'type': 'series', 'name': 'Vikings', 'poster': 'https://image.tmdb.org/t/p/w500/bQLrHIRNEVE21G0fRR2RN15jMFp.jpg', 'description': '2013-2020 • 4K Dolby Atmos • Action/Drama', 'releaseInfo': '2013-2020', 'imdbRating': '8.5'},
]

# ============ STREMIO ROUTES ============

@api_router.get('/manifest.json')
async def get_manifest():
    """Return the Stremio add-on manifest."""
    return JSONResponse(
        content=MANIFEST,
        headers={
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': '*',
            'Content-Type': 'application/json',
        }
    )


# ============ STREMIO CATALOG ============

@api_router.get('/catalog/{catalog_type}/{catalog_id}.json')
async def get_catalog(catalog_type: str, catalog_id: str):
    """Handle Stremio catalog requests - serves curated 4K Atmos content."""
    logger.info(f'Catalog request: type={catalog_type}, id={catalog_id}')
    
    metas = []
    
    if catalog_type == 'movie' and catalog_id == 'atmos4k-movies':
        metas = CATALOG_MOVIES
    elif catalog_type == 'series' and catalog_id == 'atmos4k-series':
        metas = CATALOG_SERIES
    
    return JSONResponse(
        content={'metas': metas},
        headers={
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': '*',
            'Content-Type': 'application/json',
        }
    )

@api_router.get('/catalog/{catalog_type}/{catalog_id}/skip={skip}.json')
async def get_catalog_skip(catalog_type: str, catalog_id: str, skip: int = 0):
    """Handle paginated Stremio catalog requests."""
    logger.info(f'Catalog request (skip={skip}): type={catalog_type}, id={catalog_id}')
    
    metas = []
    
    if catalog_type == 'movie' and catalog_id == 'atmos4k-movies':
        metas = CATALOG_MOVIES[skip:]
    elif catalog_type == 'series' and catalog_id == 'atmos4k-series':
        metas = CATALOG_SERIES[skip:]
    
    return JSONResponse(
        content={'metas': metas},
        headers={
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': '*',
            'Content-Type': 'application/json',
        }
    )


@api_router.get('/stream/{stream_type}/{stream_id}.json')
async def get_streams(stream_type: str, stream_id: str):
    """Handle Stremio stream requests for movies and series."""
    logger.info(f'Stream request: type={stream_type}, id={stream_id}')
    
    # Validate type
    if stream_type not in ('movie', 'series'):
        return JSONResponse(content={'streams': []}, headers={'Access-Control-Allow-Origin': '*'})
    
    # Check cache
    cache_key = f'{stream_type}:{stream_id}'
    cached = stream_cache.get(cache_key)
    if cached:
        logger.info(f'Cache hit for {cache_key}')
        return JSONResponse(content={'streams': cached}, headers={'Access-Control-Allow-Origin': '*'})
    
    try:
        # Parse the Stremio ID
        parsed = parse_stremio_id(stream_id)
        imdb_id = parsed['imdb_id']
        season = parsed.get('season')
        episode = parsed.get('episode')
        
        # Search providers
        results = await search_all_providers(
            imdb_id=imdb_id,
            content_type=stream_type,
            season=season,
            episode=episode,
        )
        
        logger.info(f'Provider returned {len(results)} results for {imdb_id}')
        
        # Filter for 4K + Atmos
        filtered = []
        for r in results:
            # Check both title and filename
            check_str = f'{r.title} {r.file_name}'
            if passes_quality_filter(check_str):
                filtered.append(r)
        
        logger.info(f'{len(filtered)}/{len(results)} passed 4K+Atmos filter')
        
        # Score and sort
        scored = []
        for r in filtered:
            check_str = f'{r.title} {r.file_name}'
            size_gb = r.size / (1024**3) if r.size > 0 else 0
            s = score_release(check_str, size_gb=size_gb, seeders=r.seeders)
            scored.append((s, r))
        
        scored.sort(key=lambda x: x[0], reverse=True)
        
        # Take top 5
        top_results = scored[:5]
        
        # Build Stremio stream objects
        streams = []
        for score, r in top_results:
            try:
                # Extract title info for display
                title_info = extract_title_info(f'{r.title} {r.file_name}')
                stream_title = build_stream_title(title_info, r.source)
                
                # Build description
                size_str = format_size(r.size) if r.size > 0 else 'Unknown size'
                desc_parts = []
                if r.source:
                    desc_parts.append(r.source)
                desc_parts.append(size_str)
                if r.seeders > 0:
                    desc_parts.append(f'{r.seeders} seeds')
                tags = get_quality_tags(f'{r.title} {r.file_name}')
                if tags:
                    desc_parts.append(' | '.join(tags))
                description = ' \u2022 '.join(desc_parts)
                
                # Use direct URL from Comet (already resolved via Real-Debrid)
                # or fall back to our own Real-Debrid resolution
                download_url = None
                if r.direct_url:
                    download_url = r.direct_url
                elif r.info_hash:
                    try:
                        download_url = await resolve_magnet(
                            info_hash=r.info_hash,
                            file_idx=r.file_idx,
                            target_season=season,
                            target_episode=episode,
                        )
                    except Exception as e:
                        logger.warning(f'Real-Debrid resolution failed for {r.info_hash[:8]}: {e}')
                
                stream_obj = {
                    'name': 'Atmos 4K',
                    'title': stream_title,
                    'description': description,
                }
                
                if download_url:
                    stream_obj['url'] = download_url
                    stream_obj['behaviorHints'] = {
                        'notWebReady': True,
                    }
                elif r.info_hash:
                    # Fallback to info hash for Stremio to handle
                    stream_obj['infoHash'] = r.info_hash
                    if r.file_idx is not None:
                        stream_obj['fileIdx'] = r.file_idx
                
                streams.append(stream_obj)
                
            except Exception as e:
                logger.warning(f'Failed to build stream object: {e}')
                continue
        
        logger.info(f'Returning {len(streams)} streams for {stream_id}')
        
        # Cache results
        if streams:
            stream_cache.set(cache_key, streams, ttl=300)
        
        return JSONResponse(
            content={'streams': streams},
            headers={'Access-Control-Allow-Origin': '*'}
        )
        
    except Exception as e:
        logger.error(f'Stream handler error: {type(e).__name__}: {e}')
        return JSONResponse(
            content={'streams': []},
            headers={'Access-Control-Allow-Origin': '*'}
        )


# ============ HEALTH & STATUS ============

@api_router.get('/health')
async def health_check():
    """Health check endpoint with service status."""
    status = {
        'status': 'healthy',
        'services': {
            'realdebrid': {'status': 'unknown', 'details': ''},
            'comet': {'status': 'unknown', 'details': ''},
        },
        'addon': {
            'name': MANIFEST['name'],
            'version': MANIFEST['version'],
            'id': MANIFEST['id'],
        },
        'cache': {
            'entries': stream_cache.size,
        },
    }
    
    # Check Real-Debrid
    try:
        user = await check_token()
        username = user.get('username', 'N/A')
        premium = user.get('premium', 0)
        expiration = user.get('expiration', 'N/A')
        status['services']['realdebrid'] = {
            'status': 'healthy' if premium > 0 else 'degraded',
            'details': f'User: {username}, Premium until: {expiration}',
            'username': username,
            'premium': premium > 0,
            'expiration': expiration,
        }
    except Exception as e:
        status['services']['realdebrid'] = {
            'status': 'down',
            'details': f'Error: {type(e).__name__}',
        }
        status['status'] = 'degraded'
    
    # Check Comet (connectivity test)
    try:
        import httpx
        async with httpx.AsyncClient(timeout=10) as http_client:
            resp = await http_client.get('https://comet.elfhosted.com/manifest.json')
            if resp.status_code == 200:
                status['services']['comet'] = {
                    'status': 'healthy',
                    'details': 'Accessible',
                }
            else:
                status['services']['comet'] = {
                    'status': 'degraded',
                    'details': f'HTTP {resp.status_code}',
                }
    except Exception as e:
        status['services']['comet'] = {
            'status': 'degraded',
            'details': f'Connectivity issue: {type(e).__name__}',
        }
    
    # Overall status
    service_statuses = [s['status'] for s in status['services'].values()]
    if 'down' in service_statuses:
        status['status'] = 'degraded'
    elif all(s == 'healthy' for s in service_statuses):
        status['status'] = 'healthy'
    else:
        status['status'] = 'degraded'
    
    return JSONResponse(
        content=status,
        headers={'Access-Control-Allow-Origin': '*'}
    )


@api_router.get('/configure')
async def configure_page():
    """Simple HTML configure page for Stremio."""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Atmos 4K Only - Configure</title>
        <style>
            body { font-family: -apple-system, system-ui, sans-serif; background: #0a0b0e; color: #f5f0e8; padding: 2rem; max-width: 600px; margin: 0 auto; }
            h1 { color: #F5C451; }
            .env-var { background: #1a1b1e; padding: 0.5rem 1rem; border-radius: 0.5rem; margin: 0.5rem 0; border: 1px solid rgba(255,255,255,0.1); }
            .var-name { color: #F5C451; font-family: monospace; }
            .required { color: #ef4444; font-size: 0.75rem; }
            .optional { color: #6b7280; font-size: 0.75rem; }
        </style>
    </head>
    <body>
        <h1>Atmos 4K Only</h1>
        <p>Stremio add-on that returns only 4K Dolby Atmos streams through Real-Debrid.</p>
        <h2>Required Environment Variables</h2>
        <div class="env-var">
            <span class="var-name">REAL_DEBRID_TOKEN</span> <span class="required">required</span>
            <p>Your Real-Debrid API token from <a href="https://real-debrid.com/apitoken" style="color:#F5C451">real-debrid.com/apitoken</a></p>
        </div>
        <div class="env-var">
            <span class="var-name">MONGO_URL</span> <span class="optional">optional</span>
            <p>MongoDB connection string for caching.</p>
        </div>
        <h2>Optional Variables</h2>
        <div class="env-var">
            <span class="var-name">PORT</span> <span class="optional">optional</span>
            <p>Server port (default: 8001)</p>
        </div>
        <div class="env-var">
            <span class="var-name">NODE_ENV</span> <span class="optional">optional</span>
            <p>Environment mode (development/production)</p>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html)


@api_router.get('/stats')
async def get_stats():
    """Get add-on usage statistics."""
    try:
        total_requests = await db.request_logs.count_documents({})
        recent = await db.request_logs.find(
            {}, {'_id': 0, 'timestamp': 1, 'path': 1, 'status': 1, 'type': 1, 'imdb_id': 1}
        ).sort('timestamp', -1).limit(10).to_list(10)
        
        return JSONResponse(
            content={
                'total_requests': total_requests,
                'recent_requests': recent,
                'cache_entries': stream_cache.size,
            },
            headers={'Access-Control-Allow-Origin': '*'}
        )
    except Exception:
        return JSONResponse(
            content={'total_requests': 0, 'recent_requests': [], 'cache_entries': stream_cache.size},
            headers={'Access-Control-Allow-Origin': '*'}
        )


# ============ ROOT / CATCH-ALL ============

@api_router.get('/')
async def api_root():
    return JSONResponse(
        content={
            'addon': MANIFEST['name'],
            'version': MANIFEST['version'],
            'manifest': '/api/manifest.json',
            'health': '/api/health',
        },
        headers={'Access-Control-Allow-Origin': '*'}
    )


# Include the router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)


# Request logging middleware
@app.middleware('http')
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    # Add CORS headers to all responses
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = '*'
    return response


@app.on_event('shutdown')
async def shutdown_db_client():
    client.close()


logger.info(f'Atmos 4K Only add-on v{MANIFEST["version"]} starting...')
logger.info(f'Manifest URL: /api/manifest.json')
