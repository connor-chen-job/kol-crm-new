#!/usr/bin/env python3
"""Import KOL data to production server via API."""

import json
import sys
import time
from pathlib import Path

import httpx

SERVER = "http://18.177.157.202:3000"
EMAIL = "admin@kol-crm.com"
PASSWORD = "5cf7f9c069d08072b4a1031f"

SCRIPTS = Path(__file__).parent


def login(client):
    resp = client.post(f"{SERVER}/api/v1/auth/login",
        data={"username": EMAIL, "password": PASSWORD},
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    resp.raise_for_status()
    return resp.json()["access_token"]


def get_existing_handles(client, token):
    """Get all existing KOL handles to avoid duplicates."""
    handles = set()
    page = 1
    while True:
        resp = client.get(f"{SERVER}/api/v1/kols",
            params={"page": page, "page_size": 100},
            headers={"Authorization": f"Bearer {token}"})
        if resp.status_code != 200:
            print(f"  Warning: could not fetch page {page}: {resp.status_code}")
            break
        data = resp.json()
        for kol in data.get("items", []):
            for p in kol.get("platforms", []):
                if p.get("handle"):
                    handles.add(p["handle"].lower())
        if page * 100 >= data.get("total", 0):
            break
        page += 1
    return handles


def create_kol(client, token, name, contact_person="", region_id=None, tags=None, notes="", source="crawler"):
    resp = client.post(f"{SERVER}/api/v1/kols",
        json={
            "name": name,
            "contact_person": contact_person or "-",
            "contact_info": {},
            "region_id": region_id,
            "tags": tags or [],
            "pricing": {},
            "notes": notes or "",
            "source": source,
        },
        headers={"Authorization": f"Bearer {token}"})
    if resp.status_code in (200, 201):
        return resp.json()
    print(f"  Error creating {name}: {resp.status_code} {resp.text[:100]}")
    return None


def add_platform(client, token, kol_id, platform, handle, url="", followers=0):
    resp = client.post(f"{SERVER}/api/v1/kols/{kol_id}/platforms",
        json={"platform": platform, "handle": handle, "url": url or "", "followers": followers},
        headers={"Authorization": f"Bearer {token}"})
    if resp.status_code not in (200, 201):
        print(f"  Error adding platform {handle}: {resp.status_code} {resp.text[:100]}")


def import_xhunt():
    """Import XHunt data."""
    all_kols = []
    for f in ["xhunt_raw_data.json", "xhunt_cn_data.json"]:
        path = SCRIPTS / f
        if path.exists():
            data = json.loads(path.read_text())
            all_kols.extend(data.get("data", []))

    # Dedupe
    seen = set()
    unique = []
    for k in all_kols:
        u = k.get("username", "").lower()
        if u and u not in seen:
            seen.add(u)
            unique.append(k)
    return unique


def import_youtube():
    path = SCRIPTS / "youtube_kol_data.json"
    if path.exists():
        return json.loads(path.read_text())
    return []


def import_telegram():
    path = SCRIPTS / "telegram_kol_data.json"
    if path.exists():
        return json.loads(path.read_text())
    return []


def classify_region(kol):
    ai = kol.get("ai", {})
    if ai.get("is_cn"):
        return None  # Let server assign
    return None


def main():
    print(f"=== Importing KOLs to {SERVER} ===\n")

    client = httpx.Client(timeout=30.0, follow_redirects=True)

    print("Logging in...")
    token = login(client)
    print(f"Token: {token[:20]}...\n")

    print("Fetching existing handles...")
    existing = get_existing_handles(client, token)
    print(f"Existing handles: {len(existing)}\n")

    imported = 0
    skipped = 0

    # === XHunt Twitter KOLs ===
    print("--- XHunt Twitter KOLs ---")
    xhunt = import_xhunt()
    print(f"Loaded {len(xhunt)} from XHunt")

    for k in xhunt:
        handle = k.get("username_raw") or k.get("username", "")
        if not handle:
            continue
        if handle.lower() in existing:
            skipped += 1
            continue

        name = k.get("name", handle)
        profile = k.get("profile", {})
        followers = profile.get("followers_count", 0)

        kol = create_kol(client, token, name,
            tags=["Crypto"], source="crawler",
            notes=f"XHunt rank #{k.get('rank', '?')}, {followers:,} followers")

        if kol:
            add_platform(client, token, kol["id"], "twitter", handle,
                f"https://x.com/{handle}", followers=followers)
            existing.add(handle.lower())
            imported += 1
            if imported % 20 == 0:
                print(f"  ...{imported} imported")
            time.sleep(0.1)

    # === YouTube ===
    print(f"\n--- YouTube Channels ---")
    yt = import_youtube()
    print(f"Loaded {len(yt)} from YouTube")

    for ch in yt:
        title = ch.get("title", "")
        subs = ch.get("subscribers", 0)
        if subs < 10000 or not title:
            continue
        if title.lower() in existing:
            skipped += 1
            continue

        kol = create_kol(client, token, title,
            tags=["YouTube", "Education"], source="crawler",
            notes=f"YouTube: {subs:,} subscribers")

        if kol:
            add_platform(client, token, kol["id"], "youtube", title,
                f"https://youtube.com/{ch.get('custom_url', '')}", followers=subs)
            existing.add(title.lower())
            imported += 1
            time.sleep(0.1)

    # === Telegram ===
    print(f"\n--- Telegram Channels ---")
    tg = import_telegram()
    print(f"Loaded {len(tg)} from Telegram")

    for ch in tg:
        handle = ch.get("handle", "")
        members = ch.get("subscribers", 0)
        if members < 5000 or not handle:
            continue
        if handle.lower() in existing:
            skipped += 1
            continue

        name = ch.get("name", handle)
        kol = create_kol(client, token, name,
            tags=["Telegram", "Crypto"],
            notes=f"Telegram: {members:,} members")

        if kol:
            add_platform(client, token, kol["id"], "telegram", handle,
                f"https://t.me/{handle}")
            existing.add(handle.lower())
            imported += 1
            time.sleep(0.1)

    print(f"\n=== Done: {imported} imported, {skipped} skipped (duplicate) ===")


if __name__ == "__main__":
    main()
