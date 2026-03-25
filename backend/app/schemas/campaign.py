from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Campaign Request schemas
# ---------------------------------------------------------------------------


class CampaignCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    start_date: date
    end_date: date
    budget: float = Field(..., ge=0)
    status: str = "draft"


class CampaignUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    budget: float | None = Field(None, ge=0)


# ---------------------------------------------------------------------------
# Campaign Response schemas
# ---------------------------------------------------------------------------


class CampaignResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None = None
    start_date: date
    end_date: date
    budget: float
    status: str = "draft"
    collaboration_count: int = 0
    created_at: datetime
    updated_at: datetime | None = None


# ---------------------------------------------------------------------------
# Campaign Link schemas
# ---------------------------------------------------------------------------


class LinkMetricsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    campaign_link_id: UUID
    recorded_at: datetime
    views: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    engagement_rate: float | None = None


class CampaignLinkCreate(BaseModel):
    collaboration_id: str
    platform: str = Field(..., min_length=1, max_length=50)
    url: str = Field(..., min_length=1)
    published_at: datetime | None = None


class CampaignLinkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    collaboration_id: UUID
    platform: str
    url: str
    published_at: datetime | None = None
    latest_metrics: LinkMetricsResponse | None = None
    created_at: datetime
    updated_at: datetime | None = None
