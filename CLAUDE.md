# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

KOL CRM — a full-stack Key Opinion Leader relationship management system. Chinese-language UI (Element Plus zh-CN locale). Backend in Python/FastAPI, frontend in Vue 3/TypeScript, async workers via Celery.

## Architecture

```
backend/   → FastAPI (Python 3.11+), async SQLAlchemy 2.0 + asyncpg, PostgreSQL 16
frontend/  → Vue 3 + TypeScript + Vite, Element Plus UI, Pinia state, Tailwind CSS
worker/    → Celery 5.4+ with Redis broker, scheduled crawl/metrics tasks
```

**Key patterns:**
- Backend uses async throughout (async def endpoints, AsyncSession, asyncpg driver)
- Database URL scheme: `postgresql+asyncpg://`
- Auth: OAuth2 + JWT (HS256), role-based access (admin / regional_manager / bd_fulltime / bd_parttime)
- Region-based data filtering via `permissions.region_filter()` — non-admin users only see their assigned region's data
- API versioned at `/api/v1`, routes registered in `backend/app/api/v1/router.py`
- Services layer in `backend/app/services/` handles business logic
- Crawlers in `backend/app/crawlers/` (Kaito Yaps API for Twitter, YouTube Data API, Playwright-based for Instagram/Telegram)
- Frontend API clients in `frontend/src/api/`, Pinia stores in `frontend/src/stores/`
- Vite dev proxy: `/api/*` → `http://localhost:8000`

## Common Commands

### Development (Docker)
```bash
docker compose up -d              # Start all services (db, redis, backend, worker, frontend)
docker compose logs -f backend    # Tail backend logs
docker compose down               # Stop all
```

### Local Development (without Docker)

**Backend:**
```bash
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev          # Dev server on port 3000
npm run build        # Type-check + production build
npm run type-check   # TypeScript check only
```

**Worker:**
```bash
cd worker
celery -A main:celery_app worker --beat --loglevel=info
```

### Database Migrations (Alembic)
```bash
cd backend
alembic upgrade head                              # Apply all migrations
alembic revision --autogenerate -m "description"  # Create new migration
```

### Tests
```bash
cd backend
pytest                    # Run all tests
pytest tests/test_foo.py  # Run single test file
```
Test config: asyncio_mode=auto, testpaths=["tests"], uses pytest-asyncio.

### Production Deployment
```bash
cp .env.prod.example .env.prod   # Configure production env vars
./deploy.sh                       # Builds and starts via docker-compose.prod.yml
```
Production uses Gunicorn (4 Uvicorn workers), Nginx for frontend, Caddy for reverse proxy + auto-SSL.

## Environment Variables

Required in `.env` (dev) or `.env.prod` (production):
- `DATABASE_URL` — must use `postgresql+asyncpg://` scheme
- `REDIS_URL` — Celery broker and cache
- `SECRET_KEY` — JWT signing key (generate: `openssl rand -hex 32`)
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` — for Docker postgres container
- `DOMAIN` — production only, for Caddy SSL

Optional:
- `AI_API_KEY`, `AI_PROVIDER` (anthropic/openai) — AI-based KOL screening
- `KAITO_API_KEY` — Kaito Yaps API for Twitter influence data
- `YOUTUBE_API_KEY` — YouTube Data API v3

## Default Seed Data

Admin user seeded on first startup: `admin@kol-crm.com` (password set via `seed.py`, change immediately)
Default regions: US, EU, APAC, LATAM, MEA

## API Documentation

FastAPI auto-generates docs at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
