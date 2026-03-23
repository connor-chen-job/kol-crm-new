#!/usr/bin/env python3
"""Import XHunt KOL data into frontend mock data."""

import json
import random
from pathlib import Path

random.seed(42)

def load_xhunt(filepath):
    data = json.load(open(filepath))
    return data.get("data", [])

def classify_region(kol):
    ai = kol.get("ai", {})
    if ai.get("is_cn"):
        return "CN"
    loc = kol.get("profile", {}).get("location", "").lower()
    if any(x in loc for x in ["china", "hong kong", "beijing", "shanghai", "shenzhen", "singapore", "taiwan"]):
        return "CN"
    if any(x in loc for x in ["japan", "tokyo", "korea", "seoul", "india", "mumbai", "bangkok", "dubai"]):
        return "APAC"
    if any(x in loc for x in ["london", "berlin", "paris", "europe", "uk", "amsterdam", "zurich"]):
        return "EU"
    if any(x in loc for x in ["brazil", "argentina", "mexico", "latam"]):
        return "LATAM"
    return "US"  # default

def classify_tags(kol):
    name = kol.get("name", "").lower()
    desc = kol.get("profile", {}).get("description", "").lower()
    text = f"{name} {desc}"

    tags = []
    if any(x in text for x in ["defi", "swap", "lending", "yield", "aave", "uniswap"]):
        tags.append("DeFi")
    if any(x in text for x in ["bitcoin", "btc", "sats"]):
        tags.append("Bitcoin")
    if any(x in text for x in ["ethereum", "eth", ".eth"]):
        tags.append("Ethereum")
    if any(x in text for x in ["nft", "art", "punk", "ape"]):
        tags.append("NFT")
    if any(x in text for x in ["ai", "agent", "gpt", "llm", "machine learning"]):
        tags.append("AI")
    if any(x in text for x in ["trade", "trading", "chart", "signal", "alpha"]):
        tags.append("Trading")
    if any(x in text for x in ["sol", "solana"]):
        tags.append("Solana")
    if any(x in text for x in ["bnb", "binance"]):
        tags.append("BNB")
    if any(x in text for x in ["research", "analyst", "analysis", "onchain", "on-chain"]):
        tags.append("Analysis")
    if any(x in text for x in ["gaming", "game", "play"]):
        tags.append("Gaming")
    if any(x in text for x in ["vc", "invest", "fund", "capital"]):
        tags.append("VC")
    if any(x in text for x in ["build", "dev", "engineer", "protocol", "infra"]):
        tags.append("Infrastructure")

    if not tags:
        tags = ["Crypto"]
    return tags[:3]

def main():
    # Load data
    all_kols = load_xhunt("scripts/xhunt_raw_data.json")
    cn_kols = load_xhunt("scripts/xhunt_cn_data.json")

    # Merge & dedupe by username
    seen = set()
    merged = []
    for k in all_kols + cn_kols:
        username = k.get("username", "").lower()
        if username and username not in seen:
            seen.add(username)
            merged.append(k)

    print(f"Merged: {len(merged)} unique KOLs (global {len(all_kols)} + cn {len(cn_kols)})")

    # Generate mock TS entries
    entries = []
    for i, kol in enumerate(merged):
        kid = f"k-{i+1:03d}"
        pid = f"p-{i+1:03d}"
        p = kol.get("profile", {})
        handle = kol.get("username_raw", kol.get("username", ""))
        name = kol.get("name", handle)
        followers = p.get("followers_count", 0)
        region = classify_region(kol)
        tags = classify_tags(kol)

        # Estimate engagement from follower tier
        if followers > 5000000:
            eng = round(random.uniform(1.5, 3.5), 1)
        elif followers > 1000000:
            eng = round(random.uniform(2.0, 4.0), 1)
        elif followers > 500000:
            eng = round(random.uniform(2.5, 5.0), 1)
        elif followers > 100000:
            eng = round(random.uniform(3.0, 6.0), 1)
        else:
            eng = round(random.uniform(4.0, 8.0), 1)

        avg_views = int(followers * eng / 100 * random.uniform(8, 15))
        avg_likes = int(avg_views * random.uniform(0.03, 0.08))
        avg_retweets = int(avg_likes * random.uniform(0.15, 0.35))

        hours_ago = random.randint(1, 72)
        day = 22 - (hours_ago // 24)
        hour = random.randint(0, 23)

        # Escape single quotes in name
        safe_name = name.replace("'", "\\'").replace('"', '\\"')

        entry = (
            f"  {{ id: '{kid}', name: '{safe_name}', contact_person: '', "
            f"region_id: '{region}', tags: {json.dumps(tags)}, "
            f"contact_info: {{}}, pricing: {{}}, notes: '', quality_score: null, "
            f"source: 'crawler', created_at: '2026-01-{random.randint(1,28):02d}T00:00:00Z', "
            f"updated_at: '2026-03-20T00:00:00Z', platforms: [\n"
            f"    {{ id: '{pid}', kol_id: '{kid}', platform: 'twitter', "
            f"handle: '{handle}', url: 'https://x.com/{handle}', "
            f"followers: {followers}, engagement_rate: {eng}, "
            f"last_post_time: '2026-03-{day:02d}T{hour:02d}:00:00Z', "
            f"avg_views_7d: {avg_views}, avg_likes_7d: {avg_likes}, "
            f"avg_retweets_7d: {avg_retweets}, "
            f"last_scraped_at: '2026-03-22T00:00:00Z', "
            f"created_at: '2026-01-01T00:00:00Z', updated_at: null }},\n"
            f"  ]}}"
        )
        entries.append(entry)

    ts_content = "export const mockKOLs = [\n" + ",\n".join(entries) + "\n]"

    out = Path("scripts/generated_xhunt_mock.ts")
    out.write_text(ts_content)
    print(f"Generated {len(entries)} KOL entries -> {out}")

    # Also update mock/data.ts
    data_ts = Path("frontend/src/mock/data.ts").read_text()

    import re
    data_ts = re.sub(
        r'export const mockKOLs = \[.*?\n\]',
        ts_content,
        data_ts,
        flags=re.DOTALL
    )

    # Update stats
    data_ts = re.sub(
        r'my_kols: \d+, pending: \d+, in_progress: \d+, completed: \d+, total_kols: \d+',
        f'my_kols: {len(entries)}, pending: 15, in_progress: 22, completed: 8, total_kols: {len(entries)}',
        data_ts
    )

    Path("frontend/src/mock/data.ts").write_text(data_ts)
    print(f"Updated frontend/src/mock/data.ts")

    # Print summary
    regions = {}
    for kol in merged:
        r = classify_region(kol)
        regions[r] = regions.get(r, 0) + 1
    print(f"\nRegion breakdown: {json.dumps(regions)}")


if __name__ == "__main__":
    main()
