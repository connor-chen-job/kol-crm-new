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

## Development Workflow (MANDATORY)

**All code changes MUST go through Pull Request. Never push directly to main.**

### Workflow for every change:
```bash
# 1. Create feature branch
git checkout -b feat/short-description   # or fix/, refactor/, chore/

# 2. Write code

# 3. Write tests for new/changed code (MANDATORY, see "Testing Requirements" below)

# 4. Run lint + tests locally, fix until green
cd backend && ruff check . && ruff format --check . && pytest -v
cd frontend && npm run lint && npm run format:check && npm run test && npm run type-check

# 5. Commit
git add <files>
git commit -m "feat: description"

# 6. Push branch and create PR
git push -u origin feat/short-description
gh pr create --title "feat: description" --body "## Summary\n- what changed\n\n## Test plan\n- how to verify"

# 7. Wait for CI to pass (lint + tests + security + AI review)
gh pr checks <pr-number> --watch

# 8. Merge after CI passes
gh pr merge --squash
```

### Testing Requirements (MANDATORY for all agents)

**Every code change that adds or modifies business logic MUST include corresponding tests. Code without tests will not pass CI coverage gates.**

#### When you MUST write tests:
- New API endpoint → add test in `backend/tests/test_<module>.py`
- Modified API behavior → update existing test or add regression test
- New service function → add test covering success + error paths
- New Vue component logic → add test in `frontend/src/<path>/__tests__/<name>.test.ts`
- New store action/getter → add test in `frontend/src/stores/__tests__/<name>.test.ts`
- Bug fix → add test that reproduces the bug, then verify the fix

#### When you can skip tests:
- Pure config changes (env vars, Docker settings)
- Documentation-only changes
- CSS/styling-only changes with no logic
- Dependency version bumps

#### Test patterns to follow:

**Backend** (pytest + async):
```python
# backend/tests/test_<module>.py
import pytest
from httpx import AsyncClient
from tests.conftest import auth_header

class TestFeatureName:
    async def test_success_case(self, client: AsyncClient, admin_user):
        resp = await client.get("/api/v1/endpoint", headers=auth_header(admin_user))
        assert resp.status_code == 200

    async def test_unauthorized(self, client: AsyncClient):
        resp = await client.get("/api/v1/endpoint")
        assert resp.status_code == 401

    async def test_forbidden_for_wrong_role(self, client: AsyncClient, bd_user):
        resp = await client.get("/api/v1/admin-only", headers=auth_header(bd_user))
        assert resp.status_code == 403
```

**Frontend** (vitest + vue-test-utils):
```typescript
// frontend/src/stores/__tests__/feature.test.ts
import { describe, it, expect, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useFeatureStore } from '../feature'

describe('useFeatureStore', () => {
  beforeEach(() => { setActivePinia(createPinia()) })

  it('should initialize with default state', () => {
    const store = useFeatureStore()
    expect(store.items).toEqual([])
  })
})
```

#### Pre-commit checklist (run before every commit):
1. ✅ New code has corresponding tests
2. ✅ `pytest -v` passes (backend)
3. ✅ `npm run test` passes (frontend)
4. ✅ `ruff check .` clean (backend)
5. ✅ `npm run lint` clean (frontend)

### Branch naming: `feat/`, `fix/`, `refactor/`, `chore/`, `test/`
### Commit convention: `<type>: <description>` (feat | fix | security | refactor | docs | chore | test)

### CI Quality Gates (all must pass):
1. **Lint** — ruff (backend) + eslint + prettier (frontend)
2. **Backend Tests** — pytest with coverage >= 40%
3. **Frontend Tests** — type-check + vitest + build
4. **Security Scan** — pip-audit + npm audit
5. **AI Code Review** — automated review for security/correctness (PRs only)

### Code Quality Commands:
```bash
# Backend
cd backend
ruff check .              # Lint
ruff format .             # Auto-format
pytest -v                 # Tests with coverage

# Frontend
cd frontend
npm run lint              # ESLint check
npm run lint:fix          # Auto-fix lint issues
npm run format:check      # Prettier check
npm run format            # Auto-format
npm run test              # Vitest
npm run type-check        # TypeScript check
```
