#!/usr/bin/env python3
"""Scrape KOL rankings from XHunt (kol.xhunt.ai) using Playwright.

Captures the rendered KOL ranking table and extracts handle, followers,
engagement data etc. Also intercepts API calls to find the data endpoint.
"""

import json
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

OUTPUT = Path(__file__).parent / "xhunt_kol_data.json"


def scrape_xhunt_kols():
    api_responses = []

    def handle_response(response):
        url = response.url
        # Capture any JSON API responses that look like KOL data
        if response.status == 200 and ("rank" in url or "kol" in url or "list" in url):
            content_type = response.headers.get("content-type", "")
            if "json" in content_type or "application/json" in content_type:
                try:
                    data = response.json()
                    api_responses.append({"url": url, "data": data})
                    print(f"  [API] Captured: {url[:120]}")
                except Exception:
                    pass

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        )
        page = context.new_page()

        # Listen for API responses
        page.on("response", handle_response)

        print("Loading XHunt KOL ranking page...")
        page.goto("https://kol.xhunt.ai/rank?tab=kol&group=all", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(5000)

        # Try scrolling to load more
        for i in range(3):
            page.mouse.wheel(0, 2000)
            page.wait_for_timeout(2000)

        # Extract from rendered DOM
        print("Extracting KOL data from rendered page...")
        kols = page.evaluate("""
        () => {
            const rows = document.querySelectorAll('tr, [class*="row"], [class*="item"], [class*="kol"]');
            const results = [];
            rows.forEach(row => {
                const text = row.innerText || '';
                // Look for patterns like @handle, follower counts, etc.
                const handleMatch = text.match(/@(\\w+)/);
                if (handleMatch && text.length > 20) {
                    results.push({
                        text: text.replace(/\\n/g, ' | ').substring(0, 300),
                        handle: handleMatch[1],
                    });
                }
            });

            // Also try to get any table-like structure
            const tables = document.querySelectorAll('table');
            tables.forEach(table => {
                const trs = table.querySelectorAll('tr');
                trs.forEach(tr => {
                    const tds = tr.querySelectorAll('td');
                    if (tds.length >= 3) {
                        const text = Array.from(tds).map(td => td.innerText.trim()).join(' | ');
                        const handleMatch = text.match(/@(\\w+)/);
                        if (handleMatch) {
                            results.push({ text, handle: handleMatch[1] });
                        }
                    }
                });
            });

            return results;
        }
        """)

        # Also get all text content for manual parsing
        body_text = page.evaluate("() => document.body.innerText")

        # Screenshot for debugging
        page.screenshot(path=str(Path(__file__).parent / "xhunt_screenshot.png"), full_page=True)
        print(f"Screenshot saved to {Path(__file__).parent / 'xhunt_screenshot.png'}")

        browser.close()

    # Process results
    print(f"\n=== Results ===")
    print(f"DOM extracted rows: {len(kols)}")
    print(f"API responses captured: {len(api_responses)}")

    # Save everything
    output_data = {
        "dom_kols": kols,
        "api_responses": api_responses,
        "body_text_preview": body_text[:5000] if body_text else "",
    }
    OUTPUT.write_text(json.dumps(output_data, indent=2, ensure_ascii=False))
    print(f"Data saved to {OUTPUT}")

    # Print API response data if any
    for resp in api_responses:
        print(f"\nAPI endpoint: {resp['url']}")
        data = resp["data"]
        if isinstance(data, dict):
            print(f"  Keys: {list(data.keys())}")
            # Look for list data
            for key, val in data.items():
                if isinstance(val, list) and len(val) > 0:
                    print(f"  {key}: {len(val)} items")
                    if isinstance(val[0], dict):
                        print(f"  First item keys: {list(val[0].keys())}")
                        print(f"  First item: {json.dumps(val[0], ensure_ascii=False)[:300]}")

    # Print extracted handles
    if kols:
        print(f"\nExtracted handles:")
        for k in kols[:20]:
            print(f"  @{k['handle']}: {k['text'][:100]}")

    return output_data


if __name__ == "__main__":
    scrape_xhunt_kols()
