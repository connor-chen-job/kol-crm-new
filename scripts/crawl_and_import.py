#!/usr/bin/env python3
"""Unified crawl & import script — runs in GitHub Actions or locally.

Usage:
    python scripts/crawl_and_import.py youtube          # YouTube only
    python scripts/crawl_and_import.py telegram         # Telegram only
    python scripts/crawl_and_import.py youtube,telegram  # Both
    python scripts/crawl_and_import.py all               # All sources
"""

import os
import re
import sys
import time

import httpx

# Config from env or defaults
SERVER_URL = os.getenv("SERVER_URL", "http://18.177.157.202:3000")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@kol-crm.com")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "5cf7f9c069d08072b4a1031f")
YOUTUBE_API_KEY = os.getenv(
    "YOUTUBE_API_KEY", "AIzaSyApI4HXnmfpmWd_qrsQO26QQPnu7ISOpEE"
)
TWEETAPI_KEY = os.getenv("TWEETAPI_KEY", "")

YT_BASE = "https://www.googleapis.com/youtube/v3"


def login(client: httpx.Client) -> str:
    resp = client.post(
        f"{SERVER_URL}/api/v1/auth/login",
        data={"username": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def get_existing_handles(client: httpx.Client, token: str) -> set:
    handles = set()
    page = 1
    while True:
        resp = client.get(
            f"{SERVER_URL}/api/v1/kols",
            params={"page": page, "page_size": 100},
            headers={"Authorization": f"Bearer {token}"},
        )
        if resp.status_code != 200:
            break
        data = resp.json()
        for k in data.get("items", []):
            for p in k.get("platforms", []):
                if p.get("handle"):
                    handles.add(p["handle"].lower())
        if page * 100 >= data.get("total", 0):
            break
        page += 1
    return handles


def create_kol(client, token, name, tags, notes, source="crawler"):
    resp = client.post(
        f"{SERVER_URL}/api/v1/kols",
        json={
            "name": name,
            "contact_person": "-",
            "contact_info": {},
            "tags": tags,
            "pricing": {},
            "source": source,
            "notes": notes,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    if resp.status_code in (200, 201):
        return resp.json()["id"]
    return None


def add_platform(client, token, kol_id, platform, handle, url="", followers=0):
    client.post(
        f"{SERVER_URL}/api/v1/kols/{kol_id}/platforms",
        json={
            "platform": platform,
            "handle": handle,
            "url": url,
            "followers": followers,
        },
        headers={"Authorization": f"Bearer {token}"},
    )


# ─────────────── YouTube ───────────────


YOUTUBE_QUERIES = [
    "crypto trading",
    "DeFi tutorial",
    "NFT marketplace",
    "blockchain technology",
    "cryptocurrency news",
    "Bitcoin analysis",
    "Ethereum DeFi",
    "crypto portfolio",
    "altcoin gems",
    "Solana ecosystem",
    "Web3 explained",
    "GameFi play to earn",
    "AI crypto",
    "meme coin",
    "RWA tokenization",
    "crypto payment",
    "stablecoin",
    "Japanese crypto",
    "Korean crypto",
    "India crypto",
    "crypto influencer",
]


def crawl_youtube(client: httpx.Client, token: str, existing: set) -> int:
    if not YOUTUBE_API_KEY:
        print("  No YOUTUBE_API_KEY, skipping")
        return 0

    yt_client = httpx.Client(timeout=15)
    all_channels = {}

    print("  Searching YouTube channels...")
    for q in YOUTUBE_QUERIES:
        resp = yt_client.get(
            f"{YT_BASE}/search",
            params={
                "part": "snippet",
                "q": q,
                "type": "channel",
                "maxResults": 10,
                "key": YOUTUBE_API_KEY,
            },
        )
        if resp.status_code != 200:
            continue
        for item in resp.json().get("items", []):
            cid = item["snippet"]["channelId"]
            if cid not in all_channels:
                all_channels[cid] = item["snippet"]["title"]
        time.sleep(0.3)

    print(f"  Found {len(all_channels)} unique channels")

    # Get stats
    channels = []
    ids = list(all_channels.keys())
    for i in range(0, len(ids), 50):
        batch = ids[i : i + 50]
        resp = yt_client.get(
            f"{YT_BASE}/channels",
            params={
                "part": "statistics,snippet",
                "id": ",".join(batch),
                "key": YOUTUBE_API_KEY,
            },
        )
        if resp.status_code != 200:
            continue
        for ch in resp.json().get("items", []):
            subs = int(ch["statistics"].get("subscriberCount", 0))
            if subs >= 5000:
                channels.append(
                    {
                        "title": ch["snippet"]["title"],
                        "subscribers": subs,
                        "custom_url": ch["snippet"].get("customUrl", ""),
                    }
                )

    # Import
    imported = 0
    for ch in channels:
        title = ch["title"]
        if title.lower() in existing:
            continue
        kid = create_kol(
            client,
            token,
            title,
            ["YouTube", "Education"],
            f"YouTube {ch['subscribers']:,} subs",
        )
        if kid:
            add_platform(
                client,
                token,
                kid,
                "youtube",
                title,
                f"https://youtube.com/{ch.get('custom_url', '')}",
                ch["subscribers"],
            )
            existing.add(title.lower())
            imported += 1
        time.sleep(0.05)

    return imported


# ─────────────── Telegram ───────────────


def crawl_telegram(client: httpx.Client, token: str, existing: set) -> int:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("  Playwright not available, skipping Telegram")
        return 0

    channels = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
        )

        for url in [
            "https://tgstat.com/crypto",
            "https://tgstat.com/ratings/channels?sort=members&category=crypto",
            "https://tgstat.com/ratings/channels?sort=ci&category=crypto",
        ]:
            print(f"  Loading {url}...")
            page.goto(url, wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(3000)
            for _ in range(5):
                page.mouse.wheel(0, 3000)
                page.wait_for_timeout(1500)

            data = page.evaluate(
                """() => {
                const results = []; const seen = new Set();
                document.querySelectorAll('a[href*="t.me/"], a[href*="/channel/@"]').forEach(a => {
                    const href = a.href || '';
                    const m1 = href.match(/t\\.me\\/(\\w+)/);
                    const m2 = href.match(/\\/channel\\/@?(\\w+)/);
                    const handle = (m1 || m2)?.[1] || '';
                    if (!handle || seen.has(handle.toLowerCase())) return;
                    if (['share','joinchat','addstickers','proxy','socks'].includes(handle.toLowerCase())) return;
                    seen.add(handle.toLowerCase());
                    const card = a.closest('.peer-item, .channel-card, tr, [class*="card"]') || a.parentElement?.parentElement;
                    const text = card ? card.innerText : '';
                    const nums = text.match(/[\\d\\s,.]+[KMB]?/g) || [];
                    let subs = 0;
                    for (const n of nums) {
                        const c = n.replace(/[\\s,]/g, '');
                        let v = parseFloat(c);
                        if (c.endsWith('K')) v *= 1000; if (c.endsWith('M')) v *= 1000000;
                        if (v > 1000 && v < 100000000) subs = Math.max(subs, v);
                    }
                    const nameEl = card?.querySelector('h5, h4, [class*="name"], strong');
                    const name = nameEl?.innerText?.trim() || handle;
                    results.push({ handle, name: name.substring(0, 60), subscribers: Math.round(subs) });
                });
                return results;
            }"""
            )
            channels.extend(data)

        browser.close()

    # Dedupe
    seen = set()
    unique = []
    for ch in channels:
        if ch["handle"].lower() not in seen:
            seen.add(ch["handle"].lower())
            unique.append(ch)

    # Import
    imported = 0
    for ch in unique:
        handle = ch["handle"]
        name = ch["name"]
        members = ch["subscribers"]
        if members < 5000:
            continue
        if re.match(r"^[\d\s,.]+$", name):
            continue
        if len(name) <= 2:
            continue
        if handle.lower() in existing:
            continue

        kid = create_kol(
            client,
            token,
            name,
            ["Telegram", "Crypto"],
            f"Telegram {members:,} members",
        )
        if kid:
            add_platform(
                client,
                token,
                kid,
                "telegram",
                handle,
                f"https://t.me/{handle}",
                members,
            )
            existing.add(handle.lower())
            imported += 1
        time.sleep(0.05)

    return imported


# ─────────────── Main ───────────────


def main():
    sources = sys.argv[1] if len(sys.argv) > 1 else "youtube,telegram"
    if sources == "all":
        sources = "youtube,telegram"
    source_list = [s.strip() for s in sources.split(",")]

    print("=== KOL Crawl & Import ===")
    print(f"Server: {SERVER_URL}")
    print(f"Sources: {source_list}")

    client = httpx.Client(timeout=30, follow_redirects=True)

    print("\nLogging in...")
    token = login(client)
    print("  OK")

    print("Fetching existing handles...")
    existing = get_existing_handles(client, token)
    print(f"  {len(existing)} existing")

    total_imported = 0

    if "youtube" in source_list:
        print("\n--- YouTube ---")
        n = crawl_youtube(client, token, existing)
        print(f"  Imported: {n}")
        total_imported += n

    if "telegram" in source_list:
        print("\n--- Telegram ---")
        n = crawl_telegram(client, token, existing)
        print(f"  Imported: {n}")
        total_imported += n

    # Final count
    resp = client.get(
        f"{SERVER_URL}/api/v1/kols",
        params={"page_size": 1},
        headers={"Authorization": f"Bearer {token}"},
    )
    total = resp.json().get("total", "?")
    print(f"\n=== Done: {total_imported} new KOLs imported, {total} total ===")


if __name__ == "__main__":
    main()
