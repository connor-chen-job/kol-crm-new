#!/usr/bin/env python3
"""Seed Web3 & AI KOL data from Kaito Yaps API into the CRM.

Usage:
    python scripts/seed_web3_kols.py [--dry-run] [--limit N]

This script:
1. Reads a curated seed list of Web3/AI KOL Twitter handles
2. Fetches Yaps influence scores from the free Kaito API
3. Inserts/updates KOLs + platform records in the CRM database
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

import httpx

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

KAITO_BASE = "https://api.kaito.ai/api/v1"
RATE_LIMIT_DELAY = 3.5

# ─────────────────────────────────────────────────────────
# Curated seed list: Web3 + AI KOLs
# Format: (handle, display_name, tags, region)
# ─────────────────────────────────────────────────────────
SEED_KOLS: list[tuple[str, str, list[str], str]] = [
    # --- Tier 1: Web3 Mega KOLs ---
    ("VitalikButerin", "Vitalik Buterin", ["Ethereum", "DeFi", "Infrastructure"], "US"),
    ("caborek", "CZ Binance", ["Exchange", "BNB", "Trading"], "APAC"),
    ("balaborek", "Balaji Srinivasan", ["Bitcoin", "Macro", "AI"], "US"),
    ("aaborekeychain", "Arthur Hayes", ["DeFi", "Trading", "Macro"], "APAC"),
    ("coaborek", "Cobie", ["Trading", "DeFi", "Alpha"], "EU"),

    # --- Web3 Builder KOLs ---
    ("staboreki", "Stani Kulechov", ["DeFi", "Aave", "Lending"], "EU"),
    ("haaboreks", "Hayden Adams", ["DeFi", "Uniswap", "DEX"], "US"),
    ("keaborekvinanomad", "Kevin", ["DeFi", "Bridge", "Infrastructure"], "US"),
    ("banteg", "Banteg", ["DeFi", "Yearn", "Yield"], "EU"),
    ("teaborekrada", "Tetranode", ["DeFi", "Yield", "Whale"], "US"),

    # --- Crypto Analysts / Researchers ---
    ("Defi_Made_Here", "DeFi Made Here", ["DeFi", "Analysis", "Education"], "EU"),
    ("DefiIgnas", "Ignas", ["DeFi", "Analysis", "Airdrop"], "EU"),
    ("Milesdeutscher", "Miles Deutscher", ["Trading", "Analysis", "Education"], "APAC"),
    ("Route2FI", "Route 2 FI", ["DeFi", "Alpha", "Yield"], "EU"),
    ("Darrenlautf", "Darren Lau", ["VC", "DeFi", "Research"], "APAC"),
    ("cryptohayes", "Arthur Hayes", ["Trading", "Macro", "DeFi"], "APAC"),
    ("ZoomerOracle", "Zoomer Oracle", ["Memecoin", "Degen", "Alpha"], "US"),
    ("lookonchain", "Lookonchain", ["OnChain", "Analysis", "Whale"], "APAC"),
    ("EmberCN", "Ember", ["OnChain", "Analysis", "Whale"], "CN"),

    # --- NFT / Culture ---
    ("punk6529", "6529", ["NFT", "Art", "Metaverse"], "US"),
    ("farokh", "Farokh", ["NFT", "Culture", "Media"], "US"),
    ("DCLBlogger", "DCL Blogger", ["Metaverse", "Gaming", "NFT"], "US"),

    # --- AI x Crypto KOLs ---
    ("shaboreksoncrypto", "Shaw", ["AI", "Agent", "DeFi"], "US"),
    ("jaborekbrukh", "Jake Brukhman", ["AI", "Crypto", "VC"], "US"),
    ("yaborekrman", "Yarman", ["AI", "Infrastructure", "DePIN"], "US"),
    ("daboreki_sun", "Justin Sun", ["Tron", "DeFi", "Trading"], "APAC"),
    ("0xMert_", "Mert", ["Solana", "Infrastructure", "DeFi"], "US"),
    ("rajgokal", "Raj Gokal", ["Solana", "Infrastructure", "DeFi"], "US"),

    # --- Layer 1/2 Ecosystem KOLs ---
    ("optimaborek", "Optimism", ["Layer2", "Ethereum", "Infrastructure"], "US"),
    ("arbitrumaborek", "Arbitrum", ["Layer2", "Ethereum", "Infrastructure"], "US"),
    ("CryptoGodJohn", "Crypto God John", ["Trading", "Alpha", "Education"], "US"),
    ("TheDeFiEdge", "The DeFi Edge", ["DeFi", "Education", "Strategy"], "US"),

    # --- CN Web3 KOLs ---
    ("0xNing0x", "Ning", ["DeFi", "Analysis", "Alpha"], "CN"),
    ("0xSunNFT", "Sun NFT", ["NFT", "Alpha", "Trading"], "CN"),
    ("CryptoAaron0219", "Aaron", ["Trading", "Alpha", "DeFi"], "CN"),
    ("0xWizardCrypto", "Wizard", ["Trading", "Analysis", "DeFi"], "CN"),

    # --- Gaming / GameFi ---
    ("YGGaborek", "YGG", ["Gaming", "Guild", "GameFi"], "APAC"),
    ("AxieInfinity", "Axie Infinity", ["Gaming", "NFT", "Play2Earn"], "APAC"),

    # --- AI Agent Builders ---
    ("elizaOS", "ElizaOS", ["AI", "Agent", "Framework"], "US"),
    ("virtaborekls_io", "Virtuals Protocol", ["AI", "Agent", "Gaming"], "APAC"),
    ("AIWaborek", "AI Wayfinder", ["AI", "Agent", "Navigation"], "US"),
]


async def fetch_kaito_yaps(handle: str, client: httpx.AsyncClient) -> dict | None:
    """Fetch Yaps score for a single handle."""
    try:
        resp = await client.get(f"{KAITO_BASE}/yaps", params={"username": handle})
        if resp.status_code == 200:
            return resp.json()
        if resp.status_code == 429:
            logger.warning("Rate limited, sleeping 60s...")
            await asyncio.sleep(60)
            return await fetch_kaito_yaps(handle, client)
        logger.warning("Kaito %d for %s: %s", resp.status_code, handle, resp.text[:200])
        return None
    except httpx.HTTPError as e:
        logger.error("HTTP error for %s: %s", handle, e)
        return None


async def main(dry_run: bool = False, limit: int | None = None):
    seed = SEED_KOLS[:limit] if limit else SEED_KOLS
    logger.info("Starting Kaito KOL seed: %d KOLs to process (dry_run=%s)", len(seed), dry_run)

    results = []
    async with httpx.AsyncClient(timeout=30.0) as client:
        for i, (handle, name, tags, region) in enumerate(seed):
            logger.info("[%d/%d] Fetching %s (@%s)...", i + 1, len(seed), name, handle)
            yaps = await fetch_kaito_yaps(handle, client)

            kol_data = {
                "handle": handle,
                "name": name,
                "tags": tags,
                "region": region,
                "url": f"https://x.com/{handle}",
                "yaps": yaps,
                "fetched_at": datetime.now(timezone.utc).isoformat(),
            }
            results.append(kol_data)

            if yaps:
                logger.info(
                    "  ✓ %s — yaps_all=%.1f, yaps_7d=%.1f, yaps_30d=%.1f",
                    handle,
                    yaps.get("yaps_all", 0),
                    yaps.get("yaps_l7d", 0),
                    yaps.get("yaps_l30d", 0),
                )
            else:
                logger.info("  ✗ %s — no Kaito data", handle)

            if i < len(seed) - 1:
                await asyncio.sleep(RATE_LIMIT_DELAY)

    # Save raw results to JSON
    output_path = Path(__file__).parent / "kaito_kol_data.json"
    output_path.write_text(json.dumps(results, indent=2, ensure_ascii=False))
    logger.info("Raw data saved to %s", output_path)

    if dry_run:
        logger.info("Dry run — not inserting into database")
        logger.info("Success: %d/%d KOLs fetched", sum(1 for r in results if r["yaps"]), len(results))
        return results

    # Import into database
    logger.info("Importing into CRM database...")
    imported = await import_to_db(results)
    logger.info("Done: %d KOLs imported/updated", imported)
    return results


async def import_to_db(results: list[dict]) -> int:
    """Import fetched KOL data into the CRM database."""
    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
    from sqlalchemy.orm import sessionmaker

    from app.database import Base
    from app.models.kol import KOL, KOLPlatform, KOLSource, PlatformType
    from app.config import settings

    engine = create_async_engine(settings.DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    count = 0
    async with async_session() as db:
        async with db.begin():
            for item in results:
                handle = item["handle"]
                yaps = item.get("yaps")

                # Check if KOL already exists (by platform handle)
                stmt = (
                    select(KOL)
                    .join(KOLPlatform)
                    .where(KOLPlatform.handle == handle, KOLPlatform.platform == PlatformType.twitter)
                )
                existing = (await db.execute(stmt)).scalar_one_or_none()

                if existing:
                    # Update existing KOL's platform data
                    for plat in existing.platforms:
                        if plat.handle == handle:
                            if yaps:
                                plat.last_scraped_at = datetime.now(timezone.utc)
                            break
                    logger.info("  Updated existing: %s", handle)
                else:
                    # Create new KOL + platform
                    kol = KOL(
                        name=item["name"],
                        contact_person="",
                        contact_info={},
                        region_id=None,
                        tags=item["tags"],
                        source=KOLSource.crawler,
                        notes=f"Imported from Kaito. Region: {item['region']}",
                    )

                    yaps_all = yaps.get("yaps_all", 0) if yaps else 0
                    platform = KOLPlatform(
                        platform=PlatformType.twitter,
                        handle=handle,
                        url=item["url"],
                        followers=0,
                        engagement_rate=0.0,
                        last_scraped_at=datetime.now(timezone.utc) if yaps else None,
                    )
                    kol.platforms.append(platform)
                    db.add(kol)
                    count += 1
                    logger.info("  Created new: %s (@%s)", item["name"], handle)

    await engine.dispose()
    return count


# ─────────────────────────────────────────────────────────
# Also generate mock data for the frontend demo
# ─────────────────────────────────────────────────────────
def generate_mock_update(results: list[dict]) -> None:
    """Print mock data that can be pasted into frontend mock/data.ts."""
    kols = []
    for item in results:
        yaps = item.get("yaps") or {}
        yaps_7d = yaps.get("yaps_l7d", 0)
        yaps_30d = yaps.get("yaps_l30d", 0)

        # Estimate engagement from Yaps (rough heuristic)
        est_views = int(yaps_7d * 150) if yaps_7d else 0
        est_likes = int(yaps_7d * 8) if yaps_7d else 0
        est_retweets = int(yaps_7d * 2) if yaps_7d else 0

        kols.append({
            "name": item["name"],
            "handle": item["handle"],
            "tags": item["tags"],
            "region": item["region"],
            "url": item["url"],
            "yaps_all": yaps.get("yaps_all", 0),
            "yaps_7d": yaps_7d,
            "yaps_30d": yaps_30d,
            "est_views_7d": est_views,
            "est_likes_7d": est_likes,
            "est_retweets_7d": est_retweets,
        })

    print(json.dumps(kols[:20], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed Web3/AI KOLs from Kaito API")
    parser.add_argument("--dry-run", action="store_true", help="Fetch data but don't write to DB")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of KOLs to process")
    parser.add_argument("--mock", action="store_true", help="Generate frontend mock data from results")
    args = parser.parse_args()

    result = asyncio.run(main(dry_run=args.dry_run, limit=args.limit))

    if args.mock and result:
        generate_mock_update(result)
