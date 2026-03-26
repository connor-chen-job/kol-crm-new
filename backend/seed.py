"""Seed script — populate the database with default regions, an admin user,
sample KOLs (with platforms), and sample campaigns.

Usage:
    python seed.py

The script is idempotent: it checks for existing records before inserting.
"""

from __future__ import annotations

import asyncio
import os
import sys
from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session
from app.models.campaign import Campaign, CampaignStatus
from app.models.kol import KOL, KOLPlatform, KOLSource, PlatformType
from app.models.region import Region
from app.models.user import User, UserRole
from app.services.auth_service import get_password_hash

# ---------------------------------------------------------------------------
# Seed data definitions
# ---------------------------------------------------------------------------

DEFAULT_REGIONS = [
    {"name": "United States", "code": "US"},
    {"name": "Europe", "code": "EU"},
    {"name": "Asia-Pacific", "code": "APAC"},
    {"name": "Latin America", "code": "LATAM"},
    {"name": "Middle East & Africa", "code": "MEA"},
]

ADMIN_USER = {
    "email": os.environ.get("ADMIN_EMAIL", "admin@kol-crm.com"),
    "password": os.environ.get("ADMIN_PASSWORD", ""),
    "full_name": os.environ.get("ADMIN_FULL_NAME", "System Admin"),
    "role": UserRole.admin,
}

SAMPLE_KOLS = [
    {
        "name": "CryptoAlpha",
        "contact_person": "Alice Zhang",
        "contact_info": {"email": "alice@cryptoalpha.io", "telegram": "@cryptoalpha"},
        "tags": ["crypto", "defi", "web3"],
        "notes": "Top crypto influencer with strong DeFi focus.",
        "region_code": "APAC",
        "platforms": [
            {
                "platform": PlatformType.twitter,
                "handle": "@cryptoalpha",
                "url": "https://twitter.com/cryptoalpha",
                "followers": 520000,
                "engagement_rate": 3.8,
            },
            {
                "platform": PlatformType.youtube,
                "handle": "CryptoAlphaTV",
                "url": "https://youtube.com/@cryptoalphatv",
                "followers": 180000,
                "engagement_rate": 5.2,
            },
        ],
    },
    {
        "name": "DeFi Daily",
        "contact_person": "Bob Martinez",
        "contact_info": {"email": "bob@defidaily.com"},
        "tags": ["defi", "yield", "tutorials"],
        "notes": "Educational DeFi content creator.",
        "region_code": "US",
        "platforms": [
            {
                "platform": PlatformType.twitter,
                "handle": "@defidaily",
                "url": "https://twitter.com/defidaily",
                "followers": 310000,
                "engagement_rate": 4.1,
            },
            {
                "platform": PlatformType.telegram,
                "handle": "defidaily_chat",
                "url": "https://t.me/defidaily_chat",
                "followers": 45000,
                "engagement_rate": 7.0,
            },
        ],
    },
    {
        "name": "NFT Insider",
        "contact_person": "Clara Kim",
        "contact_info": {"email": "clara@nftinsider.xyz", "telegram": "@nftinsider"},
        "tags": ["nft", "art", "collectibles"],
        "notes": "NFT market analyst and collector.",
        "region_code": "EU",
        "platforms": [
            {
                "platform": PlatformType.instagram,
                "handle": "@nftinsider",
                "url": "https://instagram.com/nftinsider",
                "followers": 220000,
                "engagement_rate": 6.3,
            },
        ],
    },
    {
        "name": "Blockchain Brasil",
        "contact_person": "Diego Oliveira",
        "contact_info": {"email": "diego@blockchainbrasil.com.br"},
        "tags": ["blockchain", "latam", "regulation"],
        "notes": "Leading LATAM blockchain commentator.",
        "region_code": "LATAM",
        "platforms": [
            {
                "platform": PlatformType.twitter,
                "handle": "@blockchainbr",
                "url": "https://twitter.com/blockchainbr",
                "followers": 95000,
                "engagement_rate": 5.5,
            },
            {
                "platform": PlatformType.tiktok,
                "handle": "@blockchainbrasil",
                "url": "https://tiktok.com/@blockchainbrasil",
                "followers": 150000,
                "engagement_rate": 8.1,
            },
        ],
    },
    {
        "name": "Web3 MEA",
        "contact_person": "Fatima Al-Rashid",
        "contact_info": {"email": "fatima@web3mea.com"},
        "tags": ["web3", "mea", "fintech"],
        "notes": "Web3 advocate across Middle East & Africa.",
        "region_code": "MEA",
        "platforms": [
            {
                "platform": PlatformType.twitter,
                "handle": "@web3mea",
                "url": "https://twitter.com/web3mea",
                "followers": 72000,
                "engagement_rate": 4.9,
            },
        ],
    },
]

SAMPLE_CAMPAIGNS = [
    {
        "name": "Q1 2026 DeFi Launch",
        "description": "Product launch campaign targeting DeFi enthusiasts across multiple platforms.",
        "start_date": date(2026, 1, 15),
        "end_date": date(2026, 3, 31),
        "budget": 50000.00,
        "status": CampaignStatus.active,
    },
    {
        "name": "NFT Collection Drop",
        "description": "Community awareness campaign for the upcoming NFT collection release.",
        "start_date": date(2026, 4, 1),
        "end_date": date(2026, 5, 31),
        "budget": 25000.00,
        "status": CampaignStatus.draft,
    },
]


# ---------------------------------------------------------------------------
# Seed helpers
# ---------------------------------------------------------------------------


async def seed_regions(db: AsyncSession) -> dict[str, Region]:
    """Create default regions if they don't exist. Return a code->Region mapping."""
    regions: dict[str, Region] = {}
    for region_data in DEFAULT_REGIONS:
        result = await db.execute(select(Region).where(Region.code == region_data["code"]))
        region = result.scalar_one_or_none()
        if region is None:
            region = Region(name=region_data["name"], code=region_data["code"])
            db.add(region)
            await db.flush()
            await db.refresh(region)
            print(f"  Created region: {region.code} ({region.name})")
        else:
            print(f"  Region already exists: {region.code}")
        regions[region.code] = region
    return regions


async def seed_admin(db: AsyncSession) -> User:
    """Create the admin user if it doesn't exist."""
    result = await db.execute(select(User).where(User.email == ADMIN_USER["email"]))
    user = result.scalar_one_or_none()
    if user is None:
        password = ADMIN_USER["password"]
        if not password:
            print("  ERROR: ADMIN_PASSWORD env var is required to seed admin user.")
            print("  Usage: ADMIN_PASSWORD=<secure-password> python seed.py")
            sys.exit(1)
        user = User(
            email=ADMIN_USER["email"],
            hashed_password=get_password_hash(password),
            full_name=ADMIN_USER["full_name"],
            role=ADMIN_USER["role"],
        )
        db.add(user)
        await db.flush()
        await db.refresh(user)
        print(f"  Created admin user: {user.email}")
    else:
        print(f"  Admin user already exists: {user.email}")
    return user


async def seed_kols(db: AsyncSession, regions: dict[str, Region]) -> list[KOL]:
    """Create sample KOLs with their platforms if they don't exist."""
    kols: list[KOL] = []
    for kol_data in SAMPLE_KOLS:
        result = await db.execute(select(KOL).where(KOL.name == kol_data["name"], KOL.deleted_at.is_(None)))
        kol = result.scalar_one_or_none()
        if kol is None:
            region = regions.get(kol_data["region_code"])
            kol = KOL(
                name=kol_data["name"],
                contact_person=kol_data["contact_person"],
                contact_info=kol_data["contact_info"],
                region_id=region.id if region else None,
                tags=kol_data["tags"],
                notes=kol_data["notes"],
                source=KOLSource.manual,
            )
            db.add(kol)
            await db.flush()
            await db.refresh(kol)

            # Add platforms
            for plat_data in kol_data.get("platforms", []):
                platform = KOLPlatform(
                    kol_id=kol.id,
                    platform=plat_data["platform"],
                    handle=plat_data["handle"],
                    url=plat_data.get("url"),
                    followers=plat_data.get("followers"),
                    engagement_rate=plat_data.get("engagement_rate"),
                )
                db.add(platform)

            await db.flush()
            print(f"  Created KOL: {kol.name} with {len(kol_data.get('platforms', []))} platform(s)")
        else:
            print(f"  KOL already exists: {kol.name}")
        kols.append(kol)
    return kols


async def seed_campaigns(db: AsyncSession, admin: User) -> list[Campaign]:
    """Create sample campaigns if they don't exist."""
    campaigns: list[Campaign] = []
    for camp_data in SAMPLE_CAMPAIGNS:
        result = await db.execute(
            select(Campaign).where(
                Campaign.name == camp_data["name"],
                Campaign.deleted_at.is_(None),
            )
        )
        campaign = result.scalar_one_or_none()
        if campaign is None:
            campaign = Campaign(
                name=camp_data["name"],
                description=camp_data["description"],
                start_date=camp_data["start_date"],
                end_date=camp_data["end_date"],
                budget=camp_data["budget"],
                status=camp_data["status"],
                created_by=admin.id,
            )
            db.add(campaign)
            await db.flush()
            await db.refresh(campaign)
            print(f"  Created campaign: {campaign.name}")
        else:
            print(f"  Campaign already exists: {campaign.name}")
        campaigns.append(campaign)
    return campaigns


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


async def main() -> None:
    print("Seeding database...")

    async with async_session() as session:
        try:
            print("\n[1/4] Regions")
            regions = await seed_regions(session)

            print("\n[2/4] Admin user")
            admin = await seed_admin(session)

            print("\n[3/4] Sample KOLs")
            await seed_kols(session, regions)

            print("\n[4/4] Sample campaigns")
            await seed_campaigns(session, admin)

            await session.commit()
            print("\nSeed completed successfully.")
        except Exception:
            await session.rollback()
            print("\nSeed failed — changes rolled back.")
            raise


if __name__ == "__main__":
    asyncio.run(main())
