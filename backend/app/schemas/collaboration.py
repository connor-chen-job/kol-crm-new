from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.campaign import CampaignLinkResponse


class CollaborationStatus(str, Enum):
    PENDING = "pending"
    CONTACTED = "contacted"
    NEGOTIATING = "negotiating"
    CONTRACTED = "contracted"
    IN_PROGRESS = "in_progress"
    CONTENT_REVIEW = "content_review"
    PUBLISHED = "published"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------


class CollaborationCreate(BaseModel):
    campaign_id: int
    kol_id: int
    assigned_bd: int | None = None


class CollaborationUpdate(BaseModel):
    status: CollaborationStatus | None = None
    agreed_price: float | None = Field(None, ge=0)
    contract_notes: str | None = None
    publish_deadline: datetime | None = None


class CollaborationStatusUpdate(BaseModel):
    """Dedicated schema for the status-transition endpoint."""

    status: CollaborationStatus


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class CollaborationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    campaign_id: int
    kol_id: int
    assigned_bd: int | None = None
    status: CollaborationStatus
    agreed_price: float | None = None
    contract_notes: str | None = None
    publish_deadline: datetime | None = None
    kol_name: str | None = None
    campaign_name: str | None = None
    links: list[CampaignLinkResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime | None = None
