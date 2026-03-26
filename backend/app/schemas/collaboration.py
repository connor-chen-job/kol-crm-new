from datetime import datetime
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.campaign import CampaignLinkResponse


class CollaborationStatus(StrEnum):
    IDENTIFIED = "identified"
    CONTACTED = "contacted"
    NEGOTIATING = "negotiating"
    AGREED = "agreed"
    CONTENT_REVIEW = "content_review"
    PUBLISHED = "published"
    PAID = "paid"
    CANCELLED = "cancelled"


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------


class CollaborationCreate(BaseModel):
    campaign_id: UUID
    kol_id: UUID
    assigned_bd: UUID | None = None


class CollaborationUpdate(BaseModel):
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
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID
    campaign_id: UUID
    kol_id: UUID
    assigned_bd: UUID | None = None
    status: CollaborationStatus
    agreed_price: float | None = None
    contract_notes: str | None = None
    publish_deadline: datetime | None = None
    kol_name: str | None = None
    campaign_name: str | None = None
    links: list[CampaignLinkResponse] = Field(default_factory=list, validation_alias="campaign_links")
    created_at: datetime
    updated_at: datetime | None = None
