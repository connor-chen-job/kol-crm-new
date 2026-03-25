"""Seed the database with initial regions and roles.

Usage:
    python scripts/seed_db.py

Requires DATABASE_URL to be set in environment or .env file.
"""

import asyncio
import sys
from pathlib import Path

# Ensure the backend package is importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.config import settings  # noqa: E402
from app.database import async_session, engine  # noqa: E402
from app.models.region import Region  # noqa: E402

# Predefined regions for the KOL CRM system
SEED_REGIONS = [
    {"name": "US / EU", "code": "US_EU"},
    {"name": "Southeast Asia", "code": "SEA"},
    {"name": "Latin America", "code": "LATAM"},
    {"name": "Middle East & North Africa", "code": "MENA"},
    {"name": "CIS (Commonwealth of Independent States)", "code": "CIS"},
    {"name": "East Asia", "code": "EAST_ASIA"},
]


async def seed_regions() -> None:
    """Insert seed regions if they do not already exist."""
    from sqlalchemy import select

    async with async_session() as session:
        existing = (await session.execute(select(Region.code))).scalars().all()
        existing_codes = set(existing)

        inserted = 0
        for region_data in SEED_REGIONS:
            if region_data["code"] not in existing_codes:
                session.add(Region(**region_data))
                inserted += 1

        await session.commit()
        print(f"Regions: {inserted} inserted, {len(existing_codes)} already existed.")


def _redact_url(url: str) -> str:
    """Redact password from database URL for safe logging."""
    import re
    return re.sub(r"://[^:]+:[^@]+@", "://*****:*****@", url)


async def main() -> None:
    print(f"Seeding database: {_redact_url(settings.DATABASE_URL)}")
    await seed_regions()
    await engine.dispose()
    print("Seed complete.")


if __name__ == "__main__":
    asyncio.run(main())
