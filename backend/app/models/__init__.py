"""SQLAlchemy ORM models for the KOL CRM system."""

from app.models.affiliate import Affiliate
from app.models.audit_log import AuditLog
from app.models.campaign import Campaign, CampaignLink, CampaignStatus, LinkMetrics
from app.models.collaboration import Collaboration, CollaborationStatus, RebateType
from app.models.crawl_job import CrawlJob, CrawlJobStatus
from app.models.kol import KOL, KOLPlatform, KOLSource, PlatformType
from app.models.region import Region
from app.models.user import User, UserRole

__all__ = [
    # Core
    "Region",
    "User",
    "UserRole",
    # KOL
    "KOL",
    "KOLPlatform",
    "KOLSource",
    "PlatformType",
    # Campaign
    "Campaign",
    "CampaignStatus",
    "CampaignLink",
    "LinkMetrics",
    # Collaboration
    "Collaboration",
    "CollaborationStatus",
    "RebateType",
    # Affiliate
    "Affiliate",
    # Audit
    "AuditLog",
    # Crawler
    "CrawlJob",
    "CrawlJobStatus",
]
