#!/usr/bin/env python3
"""Scrape top crypto Twitter influencers from Feedspot."""

import json
from pathlib import Path
from playwright.sync_api import sync_playwright

OUTPUT = Path(__file__).parent / "feedspot_kol_data.json"


def scrape():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        )

        print("Loading Feedspot crypto influencers page...")
        page.goto("https://x.feedspot.com/crypto_twitter_influencers/", wait_until="networkidle", timeout=45000)
        page.wait_for_timeout(3000)

        # Scroll down to load content
        for _ in range(8):
            page.mouse.wheel(0, 2000)
            page.wait_for_timeout(1500)

        print("Extracting data...")
        kols = page.evaluate("""
        () => {
            const results = [];
            // Feedspot lists influencers in card-like divs with Twitter links
            const allLinks = document.querySelectorAll('a[href*="twitter.com"], a[href*="x.com"]');
            const seen = new Set();

            allLinks.forEach(link => {
                const href = link.href || '';
                const match = href.match(/(?:twitter\\.com|x\\.com)\\/(\\w+)\\/?$/);
                if (!match) return;
                const handle = match[1].toLowerCase();
                if (seen.has(handle) || ['home','search','explore','i','intent','share','hashtag'].includes(handle)) return;
                seen.add(handle);

                // Walk up to find the parent card/container
                let container = link.closest('[class*="card"], [class*="item"], [class*="blog"], [class*="inf"], article, li, tr') || link.parentElement?.parentElement;
                const text = container ? container.innerText.replace(/\\n/g, ' | ').trim() : '';

                // Try to extract follower count
                const followerMatch = text.match(/(\\d[\\d,.]*[KMB]?)\\s*(?:followers|Followers)/i);

                results.push({
                    handle: match[1],
                    url: href,
                    followers_text: followerMatch ? followerMatch[1] : null,
                    context: text.substring(0, 300),
                });
            });
            return results;
        }
        """)

        page.screenshot(path=str(Path(__file__).parent / "feedspot_screenshot.png"), full_page=False)
        browser.close()

    print(f"Found {len(kols)} unique handles")
    OUTPUT.write_text(json.dumps(kols, indent=2, ensure_ascii=False))

    for i, k in enumerate(kols[:50]):
        f = k.get('followers_text') or '?'
        print(f"  {i+1}. @{k['handle']} — {f} followers")

    return kols


if __name__ == "__main__":
    scrape()
