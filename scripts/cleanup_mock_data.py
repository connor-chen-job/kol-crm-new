"""Delete ALL mock/fake KOL data from the database.

Usage:
    python scripts/cleanup_mock_data.py

Requires DATABASE_URL environment variable (postgresql+asyncpg:// scheme).
"""

from __future__ import annotations

import asyncio
import os
import sys

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Tables to clean, ordered so that child/FK tables are deleted first.
TABLES_IN_ORDER = [
    "link_metrics",
    "campaign_links",
    "collaborations",
    "kol_platforms",
    "campaigns",
    "affiliates",
    "kols",
]


async def main() -> None:
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        # Try loading from backend .env
        env_path = os.path.join(os.path.dirname(__file__), "..", "backend", ".env")
        if os.path.exists(env_path):
            with open(env_path) as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("DATABASE_URL="):
                        database_url = line.split("=", 1)[1].strip().strip("\"'")
                        break

    if not database_url:
        print("ERROR: DATABASE_URL not set. Export it or add to backend/.env")
        sys.exit(1)

    # Ensure async driver
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+asyncpg://", 1)

    print(f"Connecting to: {database_url.split('@')[-1]}")  # hide credentials

    engine = create_async_engine(database_url, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        for table in TABLES_IN_ORDER:
            try:
                result = await session.execute(text(f"DELETE FROM {table}"))
                count = result.rowcount
                print(f"  {table}: deleted {count} rows")
            except Exception as exc:
                # Table might not exist — that's OK
                print(f"  {table}: skipped ({exc.__class__.__name__}: {exc})")
                await session.rollback()
                continue

        await session.commit()

    await engine.dispose()
    print("\nDone. All mock data has been removed.")


if __name__ == "__main__":
    asyncio.run(main())
