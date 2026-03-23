#!/usr/bin/env python3
"""Generate a comprehensive mock KOL dataset by merging multiple sources.

Combines:
- Feedspot scraped handles (86)
- Hand-curated DeFi/AI/CN KOLs
- Estimated follower/engagement data

Outputs TypeScript mock data for the frontend.
"""

import json
import random
import uuid
from pathlib import Path

# --- Merged KOL database ---
# (handle, name, tags, region, est_followers, est_engagement)
KOLS = [
    # === Tier 1: Mega KOLs (1M+) ===
    ("VitalikButerin", "Vitalik Buterin", ["Ethereum", "DeFi", "Infrastructure"], "US", 5320000, 3.8),
    ("saylor", "Michael Saylor", ["Bitcoin", "Macro", "Strategy"], "US", 3800000, 2.9),
    ("caborekz_binance", "CZ", ["Exchange", "BNB", "Trading"], "APAC", 8900000, 2.1),
    ("APompliano", "Anthony Pompliano", ["Bitcoin", "Macro", "VC"], "US", 1700000, 3.2),
    ("balaborekjis", "Balaji", ["Bitcoin", "Macro", "AI"], "US", 980000, 4.1),
    ("SatoshiLite", "Charlie Lee", ["Litecoin", "Mining", "Infrastructure"], "US", 1050000, 2.4),
    ("cdixon", "Chris Dixon", ["VC", "a16z", "Infrastructure"], "US", 920000, 3.5),

    # === Tier 2: Major KOLs (200K-1M) ===
    ("lookonchain", "Lookonchain", ["OnChain", "Analysis", "Whale"], "APAC", 890000, 5.1),
    ("punk6529", "6529", ["NFT", "Art", "Metaverse"], "US", 892000, 4.7),
    ("DefiIgnas", "Ignas", ["DeFi", "Analysis", "Airdrop"], "EU", 680000, 5.2),
    ("Milesdeutscher", "Miles Deutscher", ["Trading", "Analysis", "Education"], "APAC", 562000, 4.5),
    ("thedefiedge", "The DeFi Edge", ["DeFi", "Education", "Strategy"], "US", 478000, 3.9),
    ("Route2FI", "Route 2 FI", ["DeFi", "Alpha", "Yield"], "EU", 385000, 4.8),
    ("AltcoinDailyio", "Altcoin Daily", ["Trading", "Education", "Analysis"], "US", 520000, 3.6),
    ("Ashcryptoreal", "Ash Crypto", ["Trading", "Alpha", "Signals"], "APAC", 480000, 4.2),
    ("TheCryptoLark", "Lark Davis", ["Trading", "Education", "DeFi"], "APAC", 410000, 3.4),
    ("CryptoMichNL", "Michael van de Poppe", ["Trading", "Analysis", "Macro"], "EU", 720000, 3.1),
    ("CryptoGodJohn", "Crypto God John", ["Trading", "Alpha", "Education"], "US", 350000, 4.0),
    ("CryptoHayes", "Arthur Hayes", ["Trading", "Macro", "DeFi"], "APAC", 450000, 4.6),
    ("IvanOnTech", "Ivan on Tech", ["Education", "DeFi", "Analysis"], "EU", 380000, 3.3),
    ("intocryptoverse", "Benjamin Cowen", ["Analysis", "Macro", "Trading"], "US", 830000, 3.0),
    ("ErikVoorhees", "Erik Voorhees", ["Bitcoin", "DeFi", "Privacy"], "US", 720000, 2.8),
    ("aantonop", "Andreas Antonopoulos", ["Bitcoin", "Education", "Infrastructure"], "US", 680000, 3.7),
    ("0xMert_", "Mert", ["Solana", "Infrastructure", "DeFi"], "US", 320000, 5.8),
    ("davidgokhshtein", "David Gokhshtein", ["Crypto", "Media", "XRP"], "US", 650000, 2.9),

    # === DeFi / Alpha ===
    ("Defi_Made_Here", "DeFi Made Here", ["DeFi", "Education", "Strategy"], "EU", 210000, 6.1),
    ("Darrenlautf", "Darren Lau", ["VC", "DeFi", "Research"], "APAC", 156000, 3.2),
    ("banteg", "Banteg", ["DeFi", "Yearn", "Yield"], "EU", 145000, 5.5),
    ("sassal0x", "Sassal", ["Ethereum", "DeFi", "Education"], "APAC", 190000, 4.9),
    ("AltCryptoGems", "AltCryptoGems", ["Alpha", "Gems", "Trading"], "EU", 285000, 4.3),
    ("KoroushAK", "Koroush AK", ["Trading", "Analysis", "Technical"], "US", 310000, 3.8),
    ("danheld", "Dan Held", ["Bitcoin", "DeFi", "Education"], "US", 280000, 3.1),
    ("PrestonPysh", "Preston Pysh", ["Bitcoin", "Macro", "Investing"], "US", 350000, 3.5),
    ("laurashin", "Laura Shin", ["Media", "Education", "Research"], "US", 410000, 2.6),

    # === CN Web3 KOLs ===
    ("EmberCN", "Ember", ["OnChain", "Analysis", "Whale"], "CN", 245000, 4.3),
    ("0xWizard", "Wizard", ["Trading", "Analysis", "DeFi"], "CN", 178000, 3.5),
    ("0xNing0x", "Ning", ["DeFi", "Analysis", "Alpha"], "CN", 135000, 4.8),
    ("0xSunNFT", "Sun NFT", ["NFT", "Alpha", "Trading"], "CN", 92000, 5.2),
    ("CryptoAaron0219", "Aaron", ["Trading", "Alpha", "DeFi"], "CN", 88000, 4.1),

    # === AI x Crypto ===
    ("shaborekaw_ai16z", "Shaw (ai16z)", ["AI", "Agent", "DeFi"], "US", 125000, 6.8),
    ("elizaOS", "ElizaOS", ["AI", "Agent", "Framework"], "US", 98000, 5.5),

    # === Content Creators / YouTubers ===
    ("MMCrypto", "MMCrypto", ["Trading", "Education", "YouTube"], "EU", 340000, 3.0),
    ("themooncarl", "The Moon Carl", ["Trading", "Bitcoin", "Education"], "EU", 290000, 2.8),
    ("LayahHeilpern", "Layah Heilpern", ["Media", "Education", "Bitcoin"], "EU", 320000, 3.4),
    ("LadyofCrypto1", "Lady of Crypto", ["Trading", "Alpha", "Education"], "US", 195000, 4.5),
    ("MartiniGuyYT", "MartiniGuy", ["Trading", "Analysis", "YouTube"], "EU", 160000, 3.2),
    ("cryptowendyo", "Wendy O", ["Trading", "Education", "Media"], "US", 175000, 3.6),
    ("OfficialTravlad", "Travladd", ["Trading", "Gems", "Alpha"], "EU", 220000, 4.1),
    ("CamiRusso", "Cami Russo", ["Media", "DeFi", "Education"], "US", 160000, 2.9),
    ("ChicoCrypto", "Chico Crypto", ["DeFi", "Research", "YouTube"], "US", 145000, 3.8),
    ("natbrunell", "Natalie Brunell", ["Bitcoin", "Media", "Education"], "US", 280000, 3.3),

    # === Traders / Analysts ===
    ("Tradermayne", "Trader Mayne", ["Trading", "Technical", "Signals"], "US", 125000, 4.2),
    ("rovercrc", "Rover", ["Trading", "Analysis", "Macro"], "US", 220000, 3.0),
    ("cryptocred", "CryptoCred", ["Trading", "Technical", "Education"], "EU", 185000, 4.0),
    ("TheCryptoSquire", "The Crypto Squire", ["Trading", "Alpha", "Analysis"], "US", 140000, 3.7),
    ("ToneVays", "Tone Vays", ["Trading", "Bitcoin", "Technical"], "US", 175000, 2.5),
    ("paulbarron", "Paul Barron", ["Media", "AI", "DeFi"], "US", 165000, 2.8),
    ("MuroCrypto", "Muro", ["Trading", "Alpha", "Gems"], "EU", 110000, 4.6),
    ("cryptojack", "CryptoJack", ["Trading", "Education", "DeFi"], "EU", 130000, 3.4),
    ("ThinkingCrypto1", "Tony Edward", ["Media", "Bitcoin", "Education"], "US", 120000, 2.7),

    # === Infrastructure / OGs ===
    ("rogerkver", "Roger Ver", ["Bitcoin", "BCH", "Infrastructure"], "APAC", 780000, 1.8),
    ("adam3us", "Adam Back", ["Bitcoin", "Infrastructure", "Blockstream"], "EU", 620000, 2.2),
    ("Excellion", "Samson Mow", ["Bitcoin", "Infrastructure", "Mining"], "APAC", 310000, 2.9),
]


def gen_mock_ts():
    """Generate TypeScript mock data."""
    lines = []
    now_base = "2026-03-22T"

    for i, (handle, name, tags, region, followers, eng) in enumerate(KOLS):
        kid = f"k-{i+1:03d}"
        pid = f"p-{i+1:03d}"

        # Generate realistic 7d metrics from followers + engagement
        avg_views = int(followers * eng / 100 * random.uniform(8, 15))
        avg_likes = int(avg_views * random.uniform(0.03, 0.08))
        avg_retweets = int(avg_likes * random.uniform(0.15, 0.35))

        # Random last post time in last 3 days
        hours_ago = random.randint(1, 72)
        days_ago = hours_ago // 24
        hour = random.randint(0, 23)

        lines.append(
            f"  {{ id: '{kid}', name: '{name}', contact_person: '', "
            f"region_id: '{region}', tags: {json.dumps(tags)}, "
            f"contact_info: {{}}, pricing: {{}}, notes: '', quality_score: null, "
            f"source: 'crawler', created_at: '2026-01-{random.randint(1,28):02d}T00:00:00Z', "
            f"updated_at: '2026-03-20T00:00:00Z', platforms: [\n"
            f"    {{ id: '{pid}', kol_id: '{kid}', platform: 'twitter', "
            f"handle: '{handle}', url: 'https://x.com/{handle}', "
            f"followers: {followers}, engagement_rate: {eng}, "
            f"last_post_time: '2026-03-{22-days_ago:02d}T{hour:02d}:00:00Z', "
            f"avg_views_7d: {avg_views}, avg_likes_7d: {avg_likes}, "
            f"avg_retweets_7d: {avg_retweets}, "
            f"last_scraped_at: '2026-03-22T00:00:00Z', "
            f"created_at: '2026-01-01T00:00:00Z', updated_at: null }},\n"
            f"  ]}}"
        )

    ts = "export const mockKOLs = [\n" + ",\n".join(lines) + "\n]"
    return ts


if __name__ == "__main__":
    random.seed(42)
    ts = gen_mock_ts()
    out = Path(__file__).parent / "generated_mock_kols.ts"
    out.write_text(ts)
    print(f"Generated {len(KOLS)} KOLs -> {out}")
    print(f"Copy the content into frontend/src/mock/data.ts")
