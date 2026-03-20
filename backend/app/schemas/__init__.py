from app.schemas.affiliate import AffiliateCreate, AffiliateResponse, AffiliateUpdate
from app.schemas.campaign import (
    CampaignCreate,
    CampaignLinkCreate,
    CampaignLinkResponse,
    CampaignResponse,
    CampaignUpdate,
    LinkMetricsResponse,
)
from app.schemas.collaboration import (
    CollaborationCreate,
    CollaborationResponse,
    CollaborationStatus,
    CollaborationStatusUpdate,
    CollaborationUpdate,
)
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.crawl_job import (
    CrawlJobCreate,
    CrawlJobList,
    CrawlJobResponse,
    CrawlJobStatus,
)
from app.schemas.kol import (
    KOLCreate,
    KOLFilter,
    KOLListResponse,
    KOLPlatformCreate,
    KOLPlatformResponse,
    KOLResponse,
    KOLUpdate,
    Platform,
)
from app.schemas.region import RegionCreate, RegionResponse
from app.schemas.user import (
    Token,
    TokenPayload,
    UserCreate,
    UserLogin,
    UserResponse,
    UserRole,
    UserUpdate,
)

__all__ = [
    # Common
    "MessageResponse",
    "PaginatedResponse",
    # User / Auth
    "Token",
    "TokenPayload",
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "UserRole",
    "UserUpdate",
    # KOL
    "KOLCreate",
    "KOLFilter",
    "KOLListResponse",
    "KOLPlatformCreate",
    "KOLPlatformResponse",
    "KOLResponse",
    "KOLUpdate",
    "Platform",
    # Campaign
    "CampaignCreate",
    "CampaignLinkCreate",
    "CampaignLinkResponse",
    "CampaignResponse",
    "CampaignUpdate",
    "LinkMetricsResponse",
    # Collaboration
    "CollaborationCreate",
    "CollaborationResponse",
    "CollaborationStatus",
    "CollaborationStatusUpdate",
    "CollaborationUpdate",
    # Affiliate
    "AffiliateCreate",
    "AffiliateResponse",
    "AffiliateUpdate",
    # Region
    "RegionCreate",
    "RegionResponse",
    # Crawl Job
    "CrawlJobCreate",
    "CrawlJobList",
    "CrawlJobResponse",
    "CrawlJobStatus",
]
