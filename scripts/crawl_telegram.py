#!/usr/bin/env python3
"""Crawl crypto Telegram channels from TGStat and import into database."""

import asyncio
import json
import re
import sys
from pathlib import Path
from datetime import datetime

import httpx

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

TGSTAT_BASE = "https://tgstat.com"
OUTPUT = Path(__file__).parent / "telegram_kol_data.json"


def parse_number(text: str) -> int:
    """Parse '28.6M', '1.2K', '156 234' etc to int."""
    text = text.strip().replace(" ", "").replace(",", "").replace("\xa0", "")
    if not text or text == '-':
        return 0
    m = re.match(r"([\d.]+)\s*([KMB]?)", text, re.IGNORECASE)
    if not m:
        return 0
    num = float(m.group(1))
    suffix = m.group(2).upper()
    if suffix == 'K': num *= 1_000
    elif suffix == 'M': num *= 1_000_000
    elif suffix == 'B': num *= 1_000_000_000
    return int(num)


async def scrape_tgstat_crypto() -> list[dict]:
    """Scrape crypto channels from TGStat."""
    channels = []

    async with httpx.AsyncClient(timeout=20.0, follow_redirects=True, headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }) as client:
        # Fetch main crypto page
        for page_url in [
            f"{TGSTAT_BASE}/crypto",
            f"{TGSTAT_BASE}/ratings/channels?sort=members&category=crypto",
        ]:
            print(f"Fetching {page_url}...")
            resp = await client.get(page_url)
            if resp.status_code != 200:
                print(f"  Error: {resp.status_code}")
                continue

            html = resp.text

            # Parse channel cards from HTML
            # TGStat renders channel cards with data in the HTML
            # Pattern: channel link + subscriber count
            # Look for patterns like: href="/channel/@channelname" and subscriber counts

            # Find all channel entries
            # TGStat uses cards with class "peer-item" or similar
            card_pattern = re.compile(
                r'<a[^>]*href="(/channel/@?[\w_]+)"[^>]*>.*?</a>',
                re.DOTALL
            )

            # Better approach: find channel handles and nearby subscriber numbers
            handle_pattern = re.compile(r'href="/channel/@([\w_]+)"')
            handles_found = handle_pattern.findall(html)
            print(f"  Found {len(handles_found)} channel handles")

            # Also look for t.me links
            tme_pattern = re.compile(r'href="https?://t\.me/([\w_]+)"')
            tme_handles = tme_pattern.findall(html)
            handles_found = list(set(handles_found + tme_handles))

            # Get subscriber counts near each handle
            for handle in handles_found:
                if handle.lower() in ('share', 'joinchat', 'addstickers', 'proxy', 'socks'):
                    continue

                # Find the context around this handle
                idx = html.find(handle)
                if idx < 0:
                    continue
                context = html[max(0, idx-500):idx+500]

                # Extract subscriber count from context
                sub_match = re.search(r'([\d\s,.]+[KMB]?)\s*(?:subscribers?|members?|подписчик)', context, re.IGNORECASE)
                if not sub_match:
                    # Try number patterns near the handle
                    num_matches = re.findall(r'(\d[\d\s,.]*\d*)\s*[KMB]?', context)
                    subs = 0
                    for nm in num_matches:
                        n = parse_number(nm)
                        if n > 1000 and n < 100_000_000:
                            subs = max(subs, n)
                else:
                    subs = parse_number(sub_match.group(1))

                # Extract channel name
                name_match = re.search(rf'(?:>|title=")([^<"]+?)(?:</|")', context)
                name = name_match.group(1).strip() if name_match else handle

                if handle not in [c['handle'] for c in channels]:
                    channels.append({
                        'handle': handle,
                        'name': name if len(name) > 1 and len(name) < 60 else handle,
                        'subscribers': subs,
                        'url': f"https://t.me/{handle}",
                    })

    return channels


async def scrape_with_playwright() -> list[dict]:
    """Fallback: use Playwright for JS-rendered content."""
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print("Playwright not available, skipping")
        return []

    channels = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        )

        for url in [
            "https://tgstat.com/crypto",
            "https://tgstat.com/ratings/channels?sort=members&category=crypto",
        ]:
            print(f"Playwright: loading {url}...")
            await page.goto(url, wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(3000)

            # Scroll to load more
            for _ in range(5):
                await page.mouse.wheel(0, 3000)
                await page.wait_for_timeout(1500)

            # Extract data
            data = await page.evaluate("""
            () => {
                const results = [];
                const seen = new Set();
                // Look for all links to t.me or /channel/
                document.querySelectorAll('a[href*="t.me/"], a[href*="/channel/@"]').forEach(a => {
                    const href = a.href || '';
                    let handle = '';
                    const m1 = href.match(/t\\.me\\/(\\w+)/);
                    const m2 = href.match(/\\/channel\\/@?(\\w+)/);
                    handle = (m1 || m2)?.[1] || '';
                    if (!handle || seen.has(handle.toLowerCase())) return;
                    if (['share','joinchat','addstickers','proxy','socks'].includes(handle.toLowerCase())) return;
                    seen.add(handle.toLowerCase());

                    // Find parent card
                    const card = a.closest('.peer-item, .channel-card, tr, [class*="card"], [class*="item"]') || a.parentElement?.parentElement;
                    const text = card ? card.innerText : '';

                    // Extract numbers (potential subscriber count)
                    const nums = text.match(/[\\d\\s,.]+[KMB]?/g) || [];
                    let subs = 0;
                    for (const n of nums) {
                        const cleaned = n.replace(/[\\s,]/g, '');
                        let val = parseFloat(cleaned);
                        if (cleaned.endsWith('K')) val *= 1000;
                        if (cleaned.endsWith('M')) val *= 1000000;
                        if (cleaned.endsWith('B')) val *= 1000000000;
                        if (val > 1000 && val < 100000000) subs = Math.max(subs, val);
                    }

                    // Get name
                    const nameEl = card?.querySelector('h5, h4, h3, [class*="name"], [class*="title"], strong, b');
                    const name = nameEl?.innerText?.trim() || handle;

                    results.push({ handle, name: name.substring(0, 60), subscribers: Math.round(subs), url: 'https://t.me/' + handle });
                });
                return results;
            }
            """)
            channels.extend(data)
            print(f"  Found {len(data)} channels")

        await browser.close()

    # Dedupe
    seen = set()
    unique = []
    for ch in channels:
        if ch['handle'].lower() not in seen:
            seen.add(ch['handle'].lower())
            unique.append(ch)
    return unique


async def main():
    print("=== Telegram KOL Crawler (TGStat) ===\n")

    # Try HTTP first
    channels = await scrape_tgstat_crypto()
    print(f"\nHTTP scrape: {len(channels)} channels")

    # If not enough, try Playwright
    if len(channels) < 20:
        print("\nTrying Playwright for more data...")
        pw_channels = await scrape_with_playwright()
        # Merge
        seen = {c['handle'].lower() for c in channels}
        for c in pw_channels:
            if c['handle'].lower() not in seen:
                channels.append(c)
                seen.add(c['handle'].lower())
        print(f"After merge: {len(channels)} channels")

    # Sort by subscribers
    channels.sort(key=lambda x: x['subscribers'], reverse=True)

    # Print top results
    print(f"\n{'='*60}")
    print(f"{'Channel':30s} {'Handle':20s} {'Members':>10s}")
    print(f"{'='*60}")
    for ch in channels[:30]:
        print(f"{ch['name'][:30]:30s} @{ch['handle'][:20]:20s} {ch['subscribers']:>10,}")

    # Save
    OUTPUT.write_text(json.dumps(channels, indent=2, ensure_ascii=False))
    print(f"\nSaved {len(channels)} channels to {OUTPUT}")

    # Import to DB
    if channels:
        print("\n=== Importing to database ===")
        imported = await import_to_db(channels)
        print(f"Done: {imported} Telegram channels added")


async def import_to_db(channels: list[dict]) -> int:
    from sqlalchemy import select
    from app.database import async_session
    from app.models.kol import KOL, KOLPlatform, KOLSource, PlatformType
    from app.models.region import Region

    count = 0
    async with async_session() as db:
        result = await db.execute(select(Region))
        regions = {r.name: r.id for r in result.scalars().all()}

        for ch in channels:
            if ch['subscribers'] < 5000:
                continue

            # Check existing
            existing = await db.execute(
                select(KOLPlatform).where(
                    KOLPlatform.platform == PlatformType.telegram,
                    KOLPlatform.handle == ch['handle'],
                )
            )
            if existing.scalar_one_or_none():
                continue

            kol = KOL(
                name=ch['name'],
                contact_person="",
                region_id=regions.get("Asia-Pacific"),  # Most crypto TG channels are APAC
                tags=["Telegram", "Crypto"],
                source=KOLSource.crawler,
                notes=f"Telegram: {ch['subscribers']:,} members (from TGStat)",
            )
            platform = KOLPlatform(
                platform=PlatformType.telegram,
                handle=ch['handle'],
                url=ch['url'],
                followers=ch['subscribers'],
                engagement_rate=0.0,
                last_scraped_at=datetime.now(),
            )
            kol.platforms.append(platform)
            db.add(kol)
            count += 1
            print(f"  + {ch['name'][:35]:35s} {ch['subscribers']:>10,} members")

        await db.commit()
    return count


if __name__ == "__main__":
    asyncio.run(main())
