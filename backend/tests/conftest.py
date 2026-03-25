"""Shared test fixtures: async DB session, FastAPI test client, auth helpers."""

import uuid
from collections.abc import AsyncGenerator

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from redis.asyncio import Redis

from app.config import settings
from app.database import get_db
from app.main import app
from app.models.region import Region
from app.models.user import User, UserRole
from app.redis import get_redis
from app.services.auth_service import create_access_token, get_password_hash


@pytest_asyncio.fixture
async def db() -> AsyncGenerator[AsyncSession, None]:
    """Per-test DB session with its own engine to avoid event loop conflicts."""
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    session = session_factory()
    redis = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    try:
        async def _override_db():
            yield session

        async def _override_redis():
            yield redis

        app.dependency_overrides[get_db] = _override_db
        app.dependency_overrides[get_redis] = _override_redis
        # Clear rate limit keys so login tests aren't blocked
        async for key in redis.scan_iter("login_rate:*"):
            await redis.delete(key)
        yield session
    finally:
        await session.rollback()
        await session.close()
        await engine.dispose()
        await redis.aclose()
        app.dependency_overrides.pop(get_db, None)
        app.dependency_overrides.pop(get_redis, None)


@pytest_asyncio.fixture
async def client(db: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Async HTTP client bound to the FastAPI app."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------

TEST_PASSWORD = "testpass123"


@pytest_asyncio.fixture
async def test_region(db: AsyncSession) -> Region:
    code = uuid.uuid4().hex[:6].upper()
    region = Region(id=uuid.uuid4(), name=f"TEST-{code}", code=code)
    db.add(region)
    await db.commit()
    await db.refresh(region)
    return region


@pytest_asyncio.fixture
async def admin_user(db: AsyncSession, test_region: Region) -> User:
    user = User(
        email=f"admin-{uuid.uuid4().hex[:6]}@test.com",
        hashed_password=get_password_hash(TEST_PASSWORD),
        full_name="Test Admin",
        role=UserRole.admin,
        region_id=test_region.id,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@pytest_asyncio.fixture
async def bd_user(db: AsyncSession, test_region: Region) -> User:
    user = User(
        email=f"bd-{uuid.uuid4().hex[:6]}@test.com",
        hashed_password=get_password_hash(TEST_PASSWORD),
        full_name="Test BD",
        role=UserRole.bd_fulltime,
        region_id=test_region.id,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@pytest_asyncio.fixture
async def parttime_user(db: AsyncSession, test_region: Region) -> User:
    user = User(
        email=f"pt-{uuid.uuid4().hex[:6]}@test.com",
        hashed_password=get_password_hash(TEST_PASSWORD),
        full_name="Test PT",
        role=UserRole.bd_parttime,
        region_id=test_region.id,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


def auth_header(user: User) -> dict[str, str]:
    """Generate Authorization header for a user."""
    token = create_access_token(subject=str(user.id), role=user.role.value)
    return {"Authorization": f"Bearer {token}"}
