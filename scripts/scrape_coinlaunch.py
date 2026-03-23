#!/usr/bin/env python3
"""Scrape crypto KOL rankings from CoinLaunch.space using Playwright.

CoinLaunch has a public KOL leaderboard with follower counts, engagement
rates, and other metrics — no login required.
"""

import json
from pathlib import Path
from playwright.sync_api import sync_playwright

OUTPUT = Path(__file__).parent / "coinlaunch_kol_data.json"


def scrape_coinlaunch():
    api_responses = []

    def handle_response(response):
        url = response.url
        if response.status == 200:
            content_type = response.headers.get("content-type", "")
            if "json" in content_type and ("influencer" in url or "kol" in url or "api" in url):
                try:
                    data = response.json()
                    api_responses.append({"url": url, "data": data})
                    print(f"  [API] {url[:150]}")
                except Exception:
                    pass

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        )
        page = context.new_page()
        page.on("response", handle_response)

        print("Loading CoinLaunch influencer page...")
        page.goto("https://coinlaunch.space/influencers/twitter/", wait_until="networkidle", timeout=45000)
        page.wait_for_timeout(5000)

        # Screenshot
        page.screenshot(path=str(Path(__file__).parent / "coinlaunch_screenshot.png"), full_page=False)

        # Scroll to load more
        for i in range(5):
            page.mouse.wheel(0, 3000)
            page.wait_for_timeout(2000)

        # Extract all influencer data from DOM
        print("Extracting influencer data...")
        kols = page.evaluate("""
        () => {
            const results = [];
            // Try common selector patterns
            const cards = document.querySelectorAll('[class*="influencer"], [class*="card"], [class*="row"], tr');
            cards.forEach(card => {
                const text = card.innerText || '';
                const links = card.querySelectorAll('a[href*="twitter.com"], a[href*="x.com"]');
                let handle = '';
                let url = '';
                links.forEach(a => {
                    const href = a.href || '';
                    const match = href.match(/(?:twitter\\.com|x\\.com)\\/(\\w+)/);
                    if (match) {
                        handle = match[1];
                        url = href;
                    }
                });
                // Also check for @handle pattern
                if (!handle) {
                    const hMatch = text.match(/@(\\w{2,})/);
                    if (hMatch) handle = hMatch[1];
                }
                if (handle && handle.toLowerCase() !== 'undefined') {
                    // Extract numbers (followers, engagement)
                    const numbers = text.match(/[\\d,.]+[KMB]?/g) || [];
                    results.push({
                        handle,
                        url,
                        text: text.replace(/\\n/g, ' | ').substring(0, 400),
                        numbers: numbers.slice(0, 10),
                    });
                }
            });

            // Deduplicate by handle
            const seen = new Set();
            return results.filter(r => {
                if (seen.has(r.handle.toLowerCase())) return false;
                seen.add(r.handle.toLowerCase());
                return true;
            });
        }
        """)

        body_text = page.evaluate("() => document.body.innerText").strip()
        browser.close()

    print(f"\\n=== Results ===")
    print(f"DOM extracted: {len(kols)} unique KOLs")
    print(f"API responses: {len(api_responses)}")

    # Process API data if captured
    all_kols = []
    for resp in api_responses:
        data = resp["data"]
        if isinstance(data, list):
            all_kols.extend(data)
        elif isinstance(data, dict):
            for key, val in data.items():
                if isinstance(val, list) and len(val) > 0:
                    all_kols.extend(val)
                    print(f"  Found {len(val)} items in '{key}'")

    output_data = {
        "dom_kols": kols[:100],
        "api_kols": all_kols[:200],
        "body_preview": body_text[:3000],
    }
    OUTPUT.write_text(json.dumps(output_data, indent=2, ensure_ascii=False))
    print(f"Saved to {OUTPUT}")

    # Print first 20
    source = all_kols if all_kols else kols
    print(f"\\nTop KOLs found:")
    for i, k in enumerate(source[:30]):
        if isinstance(k, dict):
            handle = k.get("handle") or k.get("twitter_handle") or k.get("username") or ""
            name = k.get("name") or k.get("display_name") or handle
            followers = k.get("followers") or k.get("follower_count") or ""
            print(f"  {i+1}. @{handle} ({name}) — {followers}")

    return output_data


if __name__ == "__main__":
    scrape_coinlaunch()
