"""Abstract base class for platform crawlers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class KOLProfile:
    """Standardized KOL profile returned by all crawlers."""

    platform: str
    handle: str
    display_name: str
    url: str
    followers: int = 0
    engagement_rate: float = 0.0
    bio: str = ""
    avatar_url: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class PlatformMetrics:
    """Standardized metrics snapshot for a KOL on a single platform."""

    platform: str
    handle: str
    followers: int = 0
    following: int = 0
    posts_count: int = 0
    engagement_rate: float = 0.0
    avg_likes: float = 0.0
    avg_comments: float = 0.0
    avg_views: float = 0.0
    extra: dict[str, Any] = field(default_factory=dict)


class BaseCrawler(ABC):
    """Abstract interface that every platform-specific crawler must implement.

    Subclasses should override the three core methods and raise
    ``NotImplementedError`` until the real API / scraping logic is wired up.
    """

    platform: str = "unknown"

    @abstractmethod
    async def search_kols(
        self,
        query: str,
        *,
        limit: int = 50,
        **kwargs: Any,
    ) -> list[KOLProfile]:
        """Search for KOLs matching *query* on this platform.

        Args:
            query: Free-text search term (e.g., "crypto influencer").
            limit: Maximum number of results to return.

        Returns:
            A list of :class:`KOLProfile` objects.
        """
        ...

    @abstractmethod
    async def get_profile(self, handle: str) -> KOLProfile | None:
        """Fetch the full profile for a single KOL by handle / username.

        Returns:
            A :class:`KOLProfile` or ``None`` if the user was not found.
        """
        ...

    @abstractmethod
    async def get_metrics(self, handle: str) -> PlatformMetrics | None:
        """Fetch the latest engagement metrics for a KOL.

        Returns:
            A :class:`PlatformMetrics` or ``None`` if unavailable.
        """
        ...
