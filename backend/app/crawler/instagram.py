"""Instagram crawler implementation.

This module provides a placeholder crawler for Instagram. The structure is
ready for integration with the Instagram Graph API or a scraping backend.
"""

from __future__ import annotations

import logging
from typing import Any

from app.crawler.base import BaseCrawler, KOLProfile, PlatformMetrics

logger = logging.getLogger(__name__)


class InstagramCrawler(BaseCrawler):
    """Crawler for the Instagram platform."""

    platform: str = "instagram"

    def __init__(self, access_token: str | None = None) -> None:
        self.access_token = access_token
        # TODO: initialise httpx.AsyncClient for the Instagram Graph API

    async def search_kols(
        self,
        query: str,
        *,
        limit: int = 50,
        **kwargs: Any,
    ) -> list[KOLProfile]:
        """Search Instagram for KOL accounts matching *query*.

        Placeholder -- returns an empty list until API credentials are configured.
        """
        logger.info("InstagramCrawler.search_kols query=%r limit=%d", query, limit)

        # TODO: implement using Instagram Graph API or third-party service
        # Instagram does not have a native user-search endpoint in the public
        # Graph API -- consider using the Facebook Business Discovery API or
        # a third-party data provider.

        return []

    async def get_profile(self, handle: str) -> KOLProfile | None:
        """Fetch an Instagram user profile by handle.

        Placeholder -- returns ``None`` until API integration is complete.
        """
        logger.info("InstagramCrawler.get_profile handle=%r", handle)

        # TODO: GET /v18.0/{ig-user-id}?fields=username,name,biography,...
        # via the Instagram Graph API Business Discovery endpoint.

        return None

    async def get_metrics(self, handle: str) -> PlatformMetrics | None:
        """Fetch engagement metrics for an Instagram account.

        Placeholder -- returns ``None`` until API integration is complete.
        """
        logger.info("InstagramCrawler.get_metrics handle=%r", handle)

        # TODO: fetch recent media and compute avg likes, comments, engagement rate
        # GET /v18.0/{ig-user-id}/media?fields=like_count,comments_count,...

        return None
