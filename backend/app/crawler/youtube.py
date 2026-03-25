"""YouTube crawler — uses YouTube Data API v3 to fetch channel and video data."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.crawler.base import BaseCrawler, KOLProfile, PlatformMetrics

logger = logging.getLogger(__name__)

YT_BASE = "https://www.googleapis.com/youtube/v3"


class YouTubeCrawler(BaseCrawler):
    """Crawler for YouTube using Data API v3."""

    platform: str = "youtube"

    def __init__(self, api_key: str | None = None) -> None:
        if api_key is None:
            from app.config import settings
            api_key = settings.YOUTUBE_API_KEY or None
        self.api_key = api_key
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=15.0)
        return self._client

    async def close(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    async def search_kols(
        self,
        query: str,
        *,
        limit: int = 50,
        **kwargs: Any,
    ) -> list[KOLProfile]:
        """Search YouTube for crypto channels matching query."""
        if not self.api_key:
            logger.warning("YouTubeCrawler: no API key configured")
            return []

        client = await self._get_client()
        profiles = []

        try:
            # Search for channels
            resp = await client.get(f"{YT_BASE}/search", params={
                "part": "snippet",
                "q": query,
                "type": "channel",
                "maxResults": min(limit, 50),
                "key": self.api_key,
            })
            if resp.status_code != 200:
                logger.error("YouTube search error %d: %s", resp.status_code, resp.text[:200])
                return []

            channel_ids = [item["snippet"]["channelId"] for item in resp.json().get("items", [])]
            if not channel_ids:
                return []

            # Get stats for found channels
            resp = await client.get(f"{YT_BASE}/channels", params={
                "part": "statistics,snippet",
                "id": ",".join(channel_ids),
                "key": self.api_key,
            })
            if resp.status_code != 200:
                return []

            for ch in resp.json().get("items", []):
                stats = ch.get("statistics", {})
                snippet = ch.get("snippet", {})
                subs = int(stats.get("subscriberCount", 0))
                views = int(stats.get("viewCount", 0))
                profiles.append(KOLProfile(
                    platform="youtube",
                    handle=snippet.get("title", ""),
                    display_name=snippet.get("title", ""),
                    url=f"https://youtube.com/channel/{ch['id']}",
                    followers=subs,
                    bio=snippet.get("description", "")[:300],
                    extra={
                        "channel_id": ch["id"],
                        "custom_url": snippet.get("customUrl", ""),
                        "total_views": views,
                        "video_count": int(stats.get("videoCount", 0)),
                        "country": snippet.get("country", ""),
                    },
                ))
        except (httpx.HTTPError, KeyError, IndexError) as e:
            logger.error("YouTube search error for '%s': %s", query, e)
            return []

        return profiles

    async def get_profile(self, handle: str) -> KOLProfile | None:
        """Fetch a YouTube channel by handle, custom URL, or channel ID."""
        if not self.api_key:
            return None

        client = await self._get_client()

        try:
            # Try as channel ID first
            params: dict[str, str] = {"part": "snippet,statistics", "key": self.api_key}
            if handle.startswith("UC"):
                params["id"] = handle
            else:
                params["forHandle"] = handle

            resp = await client.get(f"{YT_BASE}/channels", params=params)
            if resp.status_code != 200:
                return None

            items = resp.json().get("items", [])
            if not items:
                # Try search as fallback
                results = await self.search_kols(handle, limit=1)
                return results[0] if results else None

            ch = items[0]
            stats = ch.get("statistics", {})
            snippet = ch.get("snippet", {})

            return KOLProfile(
                platform="youtube",
                handle=snippet.get("title", handle),
                display_name=snippet.get("title", handle),
                url=f"https://youtube.com/channel/{ch['id']}",
                followers=int(stats.get("subscriberCount", 0)),
                bio=snippet.get("description", "")[:300],
                extra={
                    "channel_id": ch["id"],
                    "total_views": int(stats.get("viewCount", 0)),
                    "video_count": int(stats.get("videoCount", 0)),
                },
            )
        except (httpx.HTTPError, KeyError, IndexError) as e:
            logger.error("YouTube get_profile error for '%s': %s", handle, e)
            return None

    async def get_metrics(self, handle: str) -> PlatformMetrics | None:
        """Fetch recent video metrics for a YouTube channel."""
        if not self.api_key:
            return None

        # First get channel profile to find channel ID
        profile = await self.get_profile(handle)
        if not profile:
            return None

        channel_id = profile.extra.get("channel_id", "")
        if not channel_id:
            return None

        client = await self._get_client()

        try:
            # Get uploads playlist
            resp = await client.get(f"{YT_BASE}/channels", params={
                "part": "contentDetails",
                "id": channel_id,
                "key": self.api_key,
            })
            if resp.status_code != 200:
                return None

            items = resp.json().get("items", [])
            if not items:
                return None

            uploads_id = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

            # Get recent videos
            resp = await client.get(f"{YT_BASE}/playlistItems", params={
                "part": "contentDetails",
                "playlistId": uploads_id,
                "maxResults": 10,
                "key": self.api_key,
            })
            if resp.status_code != 200:
                return None

            video_ids = [v["contentDetails"]["videoId"] for v in resp.json().get("items", [])]
            if not video_ids:
                return None

            # Get video stats
            resp = await client.get(f"{YT_BASE}/videos", params={
                "part": "statistics",
                "id": ",".join(video_ids),
                "key": self.api_key,
            })
            if resp.status_code != 200:
                return None

            total_views = 0
            total_likes = 0
            total_comments = 0
            count = 0
            for v in resp.json().get("items", []):
                s = v.get("statistics", {})
                total_views += int(s.get("viewCount", 0))
                total_likes += int(s.get("likeCount", 0))
                total_comments += int(s.get("commentCount", 0))
                count += 1

            if count == 0:
                return None

            return PlatformMetrics(
                platform="youtube",
                handle=profile.handle,
                followers=profile.followers,
                posts_count=profile.extra.get("video_count", 0),
                avg_views=total_views / count,
                avg_likes=total_likes / count,
                avg_comments=total_comments / count,
                extra={
                    "channel_id": channel_id,
                    "videos_sampled": count,
                    "total_channel_views": profile.extra.get("total_views", 0),
                },
            )
        except (httpx.HTTPError, KeyError, IndexError) as e:
            logger.error("YouTube get_metrics error for '%s': %s", handle, e)
            return None
