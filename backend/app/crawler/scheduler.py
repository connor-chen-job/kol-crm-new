"""Scheduler configuration for periodic crawl tasks.

This module defines the crawl schedule that the Celery beat scheduler uses
to periodically refresh KOL data from each platform. It can be imported by
the worker or used to build on-demand crawl requests from the API layer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.models.kol import PlatformType


@dataclass
class CrawlScheduleEntry:
    """A single scheduled crawl configuration."""

    platform: PlatformType
    interval_hours: int
    enabled: bool = True
    extra_params: dict[str, Any] | None = None


# Default crawl schedule -- one entry per supported platform.
# Intervals are in hours. Adjust per-platform based on rate limits and needs.
DEFAULT_CRAWL_SCHEDULE: list[CrawlScheduleEntry] = [
    CrawlScheduleEntry(
        platform=PlatformType.twitter,
        interval_hours=24,
    ),
    CrawlScheduleEntry(
        platform=PlatformType.instagram,
        interval_hours=24,
    ),
    CrawlScheduleEntry(
        platform=PlatformType.youtube,
        interval_hours=24,
    ),
    CrawlScheduleEntry(
        platform=PlatformType.telegram,
        interval_hours=24,
    ),
    CrawlScheduleEntry(
        platform=PlatformType.tiktok,
        interval_hours=24,
        enabled=False,  # TikTok crawler not yet implemented
    ),
]


def get_enabled_schedules() -> list[CrawlScheduleEntry]:
    """Return only the enabled crawl schedule entries."""
    return [entry for entry in DEFAULT_CRAWL_SCHEDULE if entry.enabled]


def get_platform_crawler(platform: PlatformType):
    """Factory that returns the appropriate crawler instance for a platform.

    For Twitter, returns KaitoCrawler which uses the free Kaito Yaps API
    to enrich KOL data. Other platforms fall back to placeholder crawlers.

    Returns:
        An instance of the platform-specific crawler.

    Raises:
        ValueError: If the platform has no crawler implementation.
    """
    from app.crawler.instagram import InstagramCrawler
    from app.crawler.kaito import KaitoCrawler
    from app.crawler.telegram import TelegramCrawler
    from app.crawler.youtube import YouTubeCrawler

    crawlers = {
        PlatformType.twitter: KaitoCrawler,
        PlatformType.instagram: InstagramCrawler,
        PlatformType.youtube: YouTubeCrawler,
        PlatformType.telegram: TelegramCrawler,
    }

    crawler_cls = crawlers.get(platform)
    if crawler_cls is None:
        raise ValueError(f"No crawler implementation for platform: {platform.value}")

    return crawler_cls()
