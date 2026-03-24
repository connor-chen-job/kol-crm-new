#!/usr/bin/env python3
"""Crawl YouTube channel data for crypto KOLs and import into database.

Uses YouTube Data API v3 to search for crypto channels and fetch stats.
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime

import httpx

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

YT_API_KEY = "AIzaSyApI4HXnmfpmWd_qrsQO26QQPnu7ISOpEE"
YT_BASE = "https://www.googleapis.com/youtube/v3"

# Known crypto YouTube KOLs — (search query, expected channel name)
KNOWN_CHANNELS = [
    "Coin Bureau", "Altcoin Daily", "Benjamin Cowen Into The Cryptoverse",
    "Anthony Pompliano", "Crypto Banter", "DataDash Nicholas Merten",
    "Paul Barron Network", "MMCrypto", "The Moon Carl", "Ivan on Tech",
    "Lark Davis crypto", "Sheldon Evans crypto", "Crypto Jebb",
    "Chico Crypto", "CryptosRUs George", "BitBoy Crypto",
    "Alex Becker crypto", "Layah Heilpern", "Natalie Brunell Bitcoin",
    "Miles Deutscher crypto", "Crypto God John", "Guy Turner Coin Bureau",
    "Aantonop Andreas Antonopoulos", "Unchained Laura Shin",
    "Bankless", "The Defiant", "Real Vision crypto",
    "Whiteboard Crypto", "99Bitcoins", "Finematics DeFi",
    "Taiki Maeda crypto", "EllioTrades crypto", "Crypto Casey",
    "Brian Jung crypto", "Andrei Jikh crypto", "Mark Moss Bitcoin",
    "Scott Melker Wolf of All Streets", "Raoul Pal Real Vision",
    "Michael Saylor Bitcoin", "CoinGecko", "CoinMarketCap",
]


async def search_channel(client: httpx.AsyncClient, query: str) -> dict | None:
    """Search YouTube for a channel."""
    resp = await client.get(f"{YT_BASE}/search", params={
        "part": "snippet",
        "q": query,
        "type": "channel",
        "maxResults": 1,
        "key": YT_API_KEY,
    })
    if resp.status_code != 200:
        print(f"  Search error {resp.status_code}: {resp.text[:100]}")
        return None
    data = resp.json()
    items = data.get("items", [])
    if not items:
        return None
    item = items[0]
    return {
        "channel_id": item["snippet"]["channelId"],
        "title": item["snippet"]["title"],
        "description": item["snippet"]["description"],
    }


async def get_channel_stats(client: httpx.AsyncClient, channel_ids: list[str]) -> list[dict]:
    """Get statistics for multiple channels (up to 50 per request)."""
    results = []
    for i in range(0, len(channel_ids), 50):
        batch = channel_ids[i:i+50]
        resp = await client.get(f"{YT_BASE}/channels", params={
            "part": "statistics,snippet,brandingSettings",
            "id": ",".join(batch),
            "key": YT_API_KEY,
        })
        if resp.status_code != 200:
            print(f"  Stats error: {resp.status_code}")
            continue
        for ch in resp.json().get("items", []):
            stats = ch.get("statistics", {})
            snippet = ch.get("snippet", {})
            results.append({
                "channel_id": ch["id"],
                "title": snippet.get("title", ""),
                "description": snippet.get("description", "")[:300],
                "custom_url": snippet.get("customUrl", ""),
                "country": snippet.get("country", ""),
                "subscribers": int(stats.get("subscriberCount", 0)),
                "views": int(stats.get("viewCount", 0)),
                "videos": int(stats.get("videoCount", 0)),
                "thumbnail": snippet.get("thumbnails", {}).get("default", {}).get("url", ""),
            })
    return results


async def get_recent_videos(client: httpx.AsyncClient, channel_id: str, max_results: int = 5) -> list[dict]:
    """Get recent video stats for a channel."""
    # First get upload playlist
    resp = await client.get(f"{YT_BASE}/channels", params={
        "part": "contentDetails",
        "id": channel_id,
        "key": YT_API_KEY,
    })
    if resp.status_code != 200:
        return []
    items = resp.json().get("items", [])
    if not items:
        return []
    uploads_id = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    # Get recent videos
    resp = await client.get(f"{YT_BASE}/playlistItems", params={
        "part": "contentDetails",
        "playlistId": uploads_id,
        "maxResults": max_results,
        "key": YT_API_KEY,
    })
    if resp.status_code != 200:
        return []
    video_ids = [v["contentDetails"]["videoId"] for v in resp.json().get("items", [])]
    if not video_ids:
        return []

    # Get video stats
    resp = await client.get(f"{YT_BASE}/videos", params={
        "part": "statistics,snippet",
        "id": ",".join(video_ids),
        "key": YT_API_KEY,
    })
    if resp.status_code != 200:
        return []

    videos = []
    for v in resp.json().get("items", []):
        s = v.get("statistics", {})
        videos.append({
            "title": v["snippet"]["title"][:100],
            "views": int(s.get("viewCount", 0)),
            "likes": int(s.get("likeCount", 0)),
            "comments": int(s.get("commentCount", 0)),
            "published": v["snippet"]["publishedAt"],
        })
    return videos


async def main():
    print(f"=== YouTube KOL Crawler ===")
    print(f"Searching {len(KNOWN_CHANNELS)} known crypto channels...\n")

    async with httpx.AsyncClient(timeout=15.0) as client:
        # Step 1: Search for channels
        channel_ids = []
        search_results = []
        for i, query in enumerate(KNOWN_CHANNELS):
            result = await search_channel(client, query)
            if result:
                channel_ids.append(result["channel_id"])
                search_results.append(result)
                print(f"  [{i+1}/{len(KNOWN_CHANNELS)}] Found: {result['title']}")
            else:
                print(f"  [{i+1}/{len(KNOWN_CHANNELS)}] Not found: {query}")
            await asyncio.sleep(0.2)  # Rate limit

        print(f"\nFound {len(channel_ids)} channels. Fetching stats...\n")

        # Step 2: Get stats for all channels
        channels = await get_channel_stats(client, channel_ids)
        channels.sort(key=lambda x: x["subscribers"], reverse=True)

        # Step 3: Get recent videos for top 20
        print("Fetching recent videos for top 20 channels...\n")
        for ch in channels[:20]:
            videos = await get_recent_videos(client, ch["channel_id"])
            ch["recent_videos"] = videos
            if videos:
                avg_views = sum(v["views"] for v in videos) // len(videos)
                avg_likes = sum(v["likes"] for v in videos) // len(videos)
                ch["avg_views_recent"] = avg_views
                ch["avg_likes_recent"] = avg_likes
                ch["last_post"] = videos[0]["published"]
            await asyncio.sleep(0.3)

        # Print results
        print(f"\n{'='*70}")
        print(f"{'Channel':35s} {'Subs':>12s} {'Avg Views':>12s} {'Videos':>8s}")
        print(f"{'='*70}")
        for ch in channels:
            print(f"{ch['title'][:35]:35s} {ch['subscribers']:>12,} {ch.get('avg_views_recent',0):>12,} {ch['videos']:>8,}")

        # Save to JSON
        output = Path(__file__).parent / "youtube_kol_data.json"
        output.write_text(json.dumps(channels, indent=2, ensure_ascii=False, default=str))
        print(f"\nSaved {len(channels)} channels to {output}")

        # Import to database
        print("\n=== Importing to database ===")
        imported = await import_to_db(channels)
        print(f"Done: {imported} YouTube platforms added")


async def import_to_db(channels: list[dict]) -> int:
    from sqlalchemy import select
    from app.database import async_session
    from app.models.kol import KOL, KOLPlatform, KOLSource, PlatformType
    from app.models.region import Region

    count = 0
    async with async_session() as db:
        # Get region map
        result = await db.execute(select(Region))
        regions = {r.name: r.id for r in result.scalars().all()}

        for ch in channels:
            if ch["subscribers"] < 10000:
                continue  # Skip small channels

            # Check if channel already exists as YouTube platform
            existing = await db.execute(
                select(KOLPlatform).where(
                    KOLPlatform.platform == PlatformType.youtube,
                    KOLPlatform.handle == ch["title"],
                )
            )
            if existing.scalar_one_or_none():
                continue

            # Check if KOL exists by name similarity (might already have Twitter)
            name = ch["title"]
            existing_kol = await db.execute(
                select(KOL).where(KOL.name.ilike(f"%{name[:15]}%"))
            )
            kol = existing_kol.scalar_one_or_none()

            avg_views = ch.get("avg_views_recent", 0)
            avg_likes = ch.get("avg_likes_recent", 0)
            last_post = None
            if ch.get("last_post"):
                try:
                    last_post = datetime.fromisoformat(ch["last_post"].replace("Z", "+00:00")).replace(tzinfo=None)
                except:
                    pass

            if kol:
                # Add YouTube platform to existing KOL
                platform = KOLPlatform(
                    kol_id=kol.id,
                    platform=PlatformType.youtube,
                    handle=ch["title"],
                    url=f"https://youtube.com/{ch.get('custom_url', '')}",
                    followers=ch["subscribers"],
                    engagement_rate=0.0,
                    avg_views_7d=avg_views,
                    avg_likes_7d=avg_likes,
                    last_post_time=last_post,
                    last_scraped_at=datetime.now(),
                )
                db.add(platform)
                count += 1
                print(f"  + Added YouTube to existing KOL: {kol.name} ({ch['subscribers']:,} subs)")
            else:
                # Create new KOL with YouTube platform
                country = ch.get("country", "")
                region_name = "United States"
                if country in ("JP",): region_name = "Asia-Pacific"
                elif country in ("KR",): region_name = "Asia-Pacific"
                elif country in ("GB", "DE", "FR", "NL"): region_name = "Europe"
                elif country in ("BR", "MX"): region_name = "Latin America"

                kol = KOL(
                    name=ch["title"],
                    contact_person="",
                    region_id=regions.get(region_name),
                    tags=["YouTube", "Education"],
                    source=KOLSource.crawler,
                    notes=f"YouTube: {ch['subscribers']:,} subscribers, {ch['videos']} videos",
                )
                platform = KOLPlatform(
                    platform=PlatformType.youtube,
                    handle=ch["title"],
                    url=f"https://youtube.com/{ch.get('custom_url', '')}",
                    followers=ch["subscribers"],
                    engagement_rate=0.0,
                    avg_views_7d=avg_views,
                    avg_likes_7d=avg_likes,
                    last_post_time=last_post,
                    last_scraped_at=datetime.now(),
                )
                kol.platforms.append(platform)
                db.add(kol)
                count += 1
                print(f"  + New KOL: {ch['title']} ({ch['subscribers']:,} subs)")

        await db.commit()
    return count


if __name__ == "__main__":
    asyncio.run(main())
