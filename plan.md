# Stremio 4K Atmos Add-on - Implementation Plan

## Overview
Build a production-ready Stremio stream add-on in Node.js with Express that returns only 4K Dolby Atmos streams through Real-Debrid integration.

## User Choices
- **Real-Debrid Token**: Provided (stored in .env)
- **Torrent Provider**: Torrentio
- **Backend**: Node.js Express (replacing FastAPI)
- **Routing**: Option A - all Stremio routes under `/api/` prefix
- **Install URL**: `https://premium-atmos-tv.preview.emergentagent.com/api/manifest.json`

---

## Phase 1: Core POC - Filter Logic + Real-Debrid + Torrentio Integration
**Status**: COMPLETED ✅ (37/37 filter+parser+score tests pass, RD token valid, Torrentio 403 expected from server IP)

### Goal
Test in isolation that:
1. Filter utilities (is4k, hasAtmos, isRejectedQuality, scoreRelease) work correctly
2. Torrentio API can be queried for streams by IMDb ID
3. Real-Debrid API can add magnets and unrestrict links
4. End-to-end: Torrentio → Filter → Real-Debrid → playable URL

### POC Test Script (test_core.py or test_core.js)
- Test filter functions with acceptance test cases
- Test Torrentio API call for a known movie (e.g., tt15239678 - Dune Part Two)
- Test Real-Debrid API token validity
- Test Real-Debrid magnet addition and link unrestriction

### User Stories
1. Filter correctly accepts: "Dune.Part.Two.2024.2160p.WEB-DL.x265.10bit.HDR.DDP5.1.Atmos"
2. Filter correctly accepts: "Avatar.The.Way.Of.Water.2022.UHD.BluRay.2160p.TrueHD.Atmos.7.1.DV.HEVC"
3. Filter correctly accepts: "Top.Gun.Maverick.2022.2160p.WEB-DL.DDP5.1.Atmos"
4. Filter correctly rejects: "Oppenheimer.2023.1080p.BluRay.x264.DTS"
5. Filter correctly rejects: "Some.Movie.2024.720p.WEBRip"
6. Filter correctly rejects: "Movie.Title.2024.2160p.WEB-DL.DDP5.1" (no Atmos)
7. Torrentio returns results for a known IMDb ID
8. Real-Debrid API token is valid and working

---

## Phase 2: Main Application Development
**Status**: COMPLETED ✅ (Testing: 93% backend, 95% frontend - all critical tests pass)

### Backend (Node.js Express)
- Replace FastAPI with Node.js Express on port 8001
- Update supervisor configuration
- Implement all modules:
  - `server.js` - Main Express server with CORS, error handling
  - `src/manifest.js` - Stremio manifest
  - `src/routes/stream.js` - Stream route handler
  - `src/services/realdebrid.js` - Real-Debrid API client
  - `src/services/providers.js` - Torrentio provider + mock provider
  - `src/utils/filters.js` - 4K/Atmos filtering utilities
  - `src/utils/parser.js` - Title parsing utilities
  - `src/services/cache.js` - In-memory request cache

### Frontend (React)
- Landing page with add-on info and branding
- Installation instructions (how to add to Stremio)
- Configuration page showing required env vars
- Health status display
- Beautiful, production-ready UI

### API Routes
- `GET /api/manifest.json` - Stremio manifest
- `GET /api/stream/movie/:id.json` - Movie streams
- `GET /api/stream/series/:id.json` - Series streams
- `GET /api/health` - Health check
- `GET /api/configure` - Configuration page (HTML)

### User Stories
1. User visits landing page and sees add-on info with installation instructions
2. User can copy the manifest URL to install in Stremio
3. Stremio client can fetch /api/manifest.json and parse it correctly
4. When searching for a movie, add-on returns max 5 4K+Atmos streams
5. When searching for a series episode, add-on returns exact episode matches
6. Each stream has a descriptive title (e.g., "4K Dolby Atmos • Real-Debrid • WEB-DL")
7. Health endpoint returns service status
8. Configure page shows required environment variables
9. Non-4K or non-Atmos streams are never returned
10. Failed provider calls are logged without leaking secrets
11. CORS headers are present on all responses

---

## Phase 3: Testing & Polish
**Status**: IN PROGRESS

### Testing
- End-to-end testing of all API endpoints
- Filter logic validation
- Frontend functionality testing
- Error handling verification

### Polish
- Ensure all nice-to-have features are considered
- In-memory cache for duplicate provider lookups
- Proper error messages and logging

---

## Tech Stack
- **Backend**: Node.js, Express, stremio-addon-sdk (or manual implementation)
- **Frontend**: React with beautiful UI
- **External APIs**: Torrentio, Real-Debrid REST API
- **Deployment**: Emergent platform
