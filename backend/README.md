# Atmos 4K Only - Stremio Add-on

A production-ready Stremio stream add-on that returns **only 4K Dolby Atmos** movie and TV streams through **Real-Debrid**.

## Features

- **4K Only**: Filters for 2160p / 4K / UHD resolution exclusively
- **Dolby Atmos**: Requires Atmos audio (TrueHD Atmos, DDP Atmos, EAC3 Atmos)
- **Real-Debrid**: Premium cached streaming with fast direct links
- **Quality Scoring**: Ranks results by REMUX > BluRay > WEB-DL, with HDR/DV bonuses
- **Smart Filtering**: Rejects CAM, TS, 1080p, and other low-quality sources
- **Series Support**: Exact season/episode matching
- **In-Memory Cache**: Reduces duplicate provider lookups

## Local Setup

```bash
# 1. Clone and install
cd backend
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env and add your REAL_DEBRID_TOKEN

# 3. Start the server
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

## Required Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `REAL_DEBRID_TOKEN` | Yes | Your Real-Debrid API token from [real-debrid.com/apitoken](https://real-debrid.com/apitoken) |
| `MONGO_URL` | Yes | MongoDB connection string |
| `DB_NAME` | No | Database name (default: atmos4k_db) |

## Deployment on Emergent

The add-on is pre-configured for Emergent deployment. Simply push your code and the platform handles the rest.

## Install in Stremio

1. Copy the manifest URL:
   ```
   https://premium-atmos-tv.preview.emergentagent.com/api/manifest.json
   ```
2. Open Stremio -> Add-ons
3. Paste the URL into the "Addon Repository URL" field
4. Click Install

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/manifest.json` | Stremio add-on manifest |
| `GET /api/stream/movie/:id.json` | Movie streams |
| `GET /api/stream/series/:id.json` | Series streams |
| `GET /api/health` | Health check with service status |
| `GET /api/configure` | Configuration page |
| `GET /api/stats` | Usage statistics |

## Architecture

```
backend/
├── server.py              # Main FastAPI app with Stremio routes
├── services/
│   ├── providers.py       # Torrentio provider + mock provider
│   ├── realdebrid.py      # Real-Debrid API client
│   └── cache.py           # In-memory TTL cache
├── utils/
│   ├── filters.py         # 4K/Atmos/quality filtering
│   └── parser.py          # Stremio ID & title parsing
├── .env.example           # Environment variable template
└── README.md              # This file
```

## Filtering Rules

**Must match ALL:**
- 4K resolution (2160p, 4K, or UHD)
- Dolby Atmos audio (Atmos, TrueHD Atmos, DDP5.1 Atmos, etc.)
- NOT rejected quality (no CAM, TS, 1080p, 720p, HDRip, XviD)

## Quality Scoring

Results are ranked by:
1. Dolby Vision (+50 pts)
2. HDR/HDR10+ (+40 pts)
3. REMUX (+35 pts)
4. BluRay (+30 pts)
5. WEB-DL (+25 pts)
6. HEVC/x265 (+20 pts)
7. File size bonus (larger = better quality)
8. Seeder count bonus
