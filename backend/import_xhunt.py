"""Import XHunt KOL data into the real database.

Reads the scraped JSON files and inserts/updates KOL + platform records.
"""

import asyncio
import json
import os
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select

from app.database import async_session
from app.models.kol import KOL, KOLPlatform, KOLSource, PlatformType
from app.models.region import Region

SCRIPTS = Path(__file__).parent.parent / "scripts"


def classify_region(kol: dict) -> str:
    ai = kol.get("ai", {})
    if ai.get("is_cn"):
        return "APAC"  # map to APAC since we have that region
    loc = kol.get("profile", {}).get("location", "").lower()
    if any(x in loc for x in ["japan", "tokyo"]):
        return "APAC"
    if any(x in loc for x in ["korea", "seoul"]):
        return "APAC"
    if any(x in loc for x in ["london", "berlin", "paris", "europe", "zurich"]):
        return "EU"
    if any(x in loc for x in ["brazil", "mexico"]):
        return "LATAM"
    if any(x in loc for x in ["dubai", "africa"]):
        return "MEA"
    return "US"


def classify_tags(kol: dict) -> list[str]:
    desc = kol.get("profile", {}).get("description", "").lower()
    name = kol.get("name", "").lower()
    text = f"{name} {desc}"
    tags = []
    if any(x in text for x in ["defi", "swap", "lending", "yield", "aave", "uniswap"]): tags.append("DeFi")
    if any(x in text for x in ["nft", "art", "punk"]): tags.append("NFT")
    if any(x in text for x in ["ai", "agent", "gpt"]): tags.append("AI")
    if any(x in text for x in ["trade", "trading", "chart"]): tags.append("Trading")
    if any(x in text for x in ["game", "gaming"]): tags.append("Gaming")
    if any(x in text for x in ["infra", "build", "protocol"]): tags.append("Infrastructure")
    if any(x in text for x in ["research", "analysis"]): tags.append("Analysis")
    if any(x in text for x in ["vc", "invest", "fund", "capital"]): tags.append("VC")
    if not tags: tags = ["Crypto"]
    return tags[:3]


async def import_kols():
    # Load XHunt data
    all_file = SCRIPTS / "xhunt_raw_data.json"
    cn_file = SCRIPTS / "xhunt_cn_data.json"

    kols_data = []
    if all_file.exists():
        kols_data += json.loads(all_file.read_text()).get("data", [])
    if cn_file.exists():
        kols_data += json.loads(cn_file.read_text()).get("data", [])

    # Dedupe
    seen = set()
    unique = []
    for k in kols_data:
        u = k.get("username", "").lower()
        if u and u not in seen:
            seen.add(u)
            unique.append(k)

    print(f"Loaded {len(unique)} unique KOLs from XHunt data")

    # Get region IDs
    async with async_session() as db:
        result = await db.execute(select(Region))
        regions = {r.name: r.id for r in result.scalars().all()}
        print(f"Regions: {list(regions.keys())}")

    imported = 0
    skipped = 0

    async with async_session() as db:
        for k in unique:
            profile = k.get("profile", {})
            handle = k.get("username_raw") or k.get("username", "")
            name = k.get("name", handle)
            followers = profile.get("followers_count", 0)

            # Check if already exists
            existing = await db.execute(
                select(KOLPlatform).where(
                    KOLPlatform.handle == handle,
                    KOLPlatform.platform == PlatformType.twitter,
                )
            )
            if existing.scalar_one_or_none():
                skipped += 1
                continue

            region_name = classify_region(k)
            region_id = regions.get(region_name)
            tags = classify_tags(k)

            kol = KOL(
                name=name,
                contact_person="",
                region_id=region_id,
                tags=tags,
                source=KOLSource.crawler,
                notes=f"XHunt rank #{k.get('rank', '?')}",
            )

            platform = KOLPlatform(
                platform=PlatformType.twitter,
                handle=handle,
                url=f"https://x.com/{handle}",
                followers=followers,
                engagement_rate=0.0,
                last_scraped_at=datetime.now(timezone.utc),
            )
            kol.platforms.append(platform)
            db.add(kol)
            imported += 1

            if imported % 50 == 0:
                print(f"  ...imported {imported}")

        await db.commit()

    print(f"\nDone: {imported} imported, {skipped} skipped (already exist)")


async def create_team_users():
    """Create the demo team users in the real database."""
    from app.services.auth_service import get_password_hash
    from app.models.user import User, UserRole

    async with async_session() as db:
        result = await db.execute(select(Region))
        regions = {r.name: r.id for r in result.scalars().all()}

        users = [
            ("kevin@kol-crm.com", "Kevin", UserRole.regional_manager, "APAC"),
            ("ethan@kol-crm.com", "Ethan", UserRole.bd_fulltime, "APAC"),
            ("sophia@kol-crm.com", "Sophia", UserRole.bd_parttime, "APAC"),
        ]

        for email, name, role, region in users:
            existing = await db.execute(select(User).where(User.email == email))
            if existing.scalar_one_or_none():
                print(f"  User exists: {email}")
                continue
            demo_password = os.environ.get("DEMO_USER_PASSWORD") or secrets.token_urlsafe(12)
            user = User(
                email=email,
                hashed_password=get_password_hash(demo_password),
                full_name=name,
                role=role,
                region_id=regions.get(region),
            )
            db.add(user)
            print(f"  Created user: {name} ({role.value}) password={'(from env)' if os.environ.get('DEMO_USER_PASSWORD') else '(auto-generated, check server logs)'}")

        await db.commit()


async def main():
    print("=== Creating team users ===")
    await create_team_users()
    print("\n=== Importing XHunt KOLs ===")
    await import_kols()

if __name__ == "__main__":
    asyncio.run(main())
