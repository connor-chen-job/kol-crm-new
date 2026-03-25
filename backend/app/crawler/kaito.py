"""Kaito Yaps crawler — fetches Web3 KOL influence data from the free Kaito API.

Free endpoint: GET https://api.kaito.ai/api/v1/yaps?username=<handle>
Rate limit: 100 calls / 5 minutes (no auth required).
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import httpx

from app.crawler.base import BaseCrawler, KOLProfile, PlatformMetrics

logger = logging.getLogger(__name__)

KAITO_BASE = "https://api.kaito.ai/api/v1"
# Respect rate limit: 100 calls / 300s → ~0.33 calls/s, add margin
RATE_LIMIT_DELAY = 3.5  # seconds between calls


class KaitoCrawler(BaseCrawler):
    """Crawler that uses the Kaito Yaps API to enrich Web3 KOL data."""

    platform: str = "twitter"

    def __init__(self, api_key: str | None = None) -> None:
        if api_key is None:
            from app.config import settings
            api_key = settings.KAITO_API_KEY or None
        self.api_key = api_key
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            headers = {"User-Agent": "KOL-CRM/1.0"}
            if self.api_key:
                headers["x-api-key"] = self.api_key
            self._client = httpx.AsyncClient(
                base_url=KAITO_BASE,
                headers=headers,
                timeout=30.0,
            )
        return self._client

    async def close(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    async def get_yaps(self, username: str, *, _retries: int = 0) -> dict | None:
        """Fetch Yaps scores for a single username (free, no auth)."""
        client = await self._get_client()
        try:
            resp = await client.get("/yaps", params={"username": username})
            if resp.status_code == 200:
                return resp.json()
            if resp.status_code == 429:
                if _retries >= 3:
                    logger.error("Kaito rate limited after %d retries for %s", _retries, username)
                    return None
                logger.warning("Kaito rate limited, sleeping 60s (retry %d/3)", _retries + 1)
                await asyncio.sleep(60)
                return await self.get_yaps(username, _retries=_retries + 1)
            logger.warning("Kaito yaps failed for %s: %d", username, resp.status_code)
            return None
        except httpx.HTTPError as e:
            logger.error("Kaito HTTP error for %s: %s", username, e)
            return None

    async def get_yaps_batch(self, usernames: list[str]) -> list[dict]:
        """Fetch Yaps for multiple usernames, respecting rate limits."""
        results = []
        for i, username in enumerate(usernames):
            data = await self.get_yaps(username)
            if data:
                results.append(data)
            if i < len(usernames) - 1:
                await asyncio.sleep(RATE_LIMIT_DELAY)
            if (i + 1) % 10 == 0:
                logger.info("Kaito progress: %d/%d fetched", i + 1, len(usernames))
        return results

    async def search_kols(
        self,
        query: str,
        *,
        limit: int = 50,
        **kwargs: Any,
    ) -> list[KOLProfile]:
        """Not directly supported by free Kaito API.

        Use get_yaps_batch with a pre-defined list of handles instead.
        """
        logger.info("KaitoCrawler.search_kols — not supported by free API, use seed list")
        return []

    async def get_profile(self, handle: str) -> KOLProfile | None:
        """Build a KOLProfile from Kaito Yaps data."""
        data = await self.get_yaps(handle)
        if not data:
            return None
        return KOLProfile(
            platform="twitter",
            handle=data.get("username", handle),
            display_name=data.get("username", handle),
            url=f"https://x.com/{data.get('username', handle)}",
            followers=0,  # Yaps API doesn't return followers
            engagement_rate=0.0,
            extra={
                "yaps_all": data.get("yaps_all", 0),
                "yaps_l7d": data.get("yaps_l7d", 0),
                "yaps_l30d": data.get("yaps_l30d", 0),
                "user_id": data.get("user_id", ""),
            },
        )

    async def get_metrics(self, handle: str) -> PlatformMetrics | None:
        """Fetch Yaps-based metrics for a handle."""
        data = await self.get_yaps(handle)
        if not data:
            return None
        return PlatformMetrics(
            platform="twitter",
            handle=data.get("username", handle),
            followers=0,
            engagement_rate=0.0,
            avg_likes=0.0,
            avg_comments=0.0,
            avg_views=0.0,
            extra={
                "yaps_all": data.get("yaps_all", 0),
                "yaps_l24h": data.get("yaps_l24h", 0),
                "yaps_l7d": data.get("yaps_l7d", 0),
                "yaps_l30d": data.get("yaps_l30d", 0),
                "yaps_l3m": data.get("yaps_l3m", 0),
            },
        )
