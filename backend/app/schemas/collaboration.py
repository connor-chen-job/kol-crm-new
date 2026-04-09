from datetime import date, datetime
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.campaign import CampaignLinkResponse


class CollaborationStatus(StrEnum):
    YET_ASSIGNED_BD = "yet_assigned_bd"
    ASSIGNED_BD = "assigned_bd"
    CONTACTED = "contacted"
    RESPONDED = "responded"
    CONFIRMED = "confirmed"
    WHITELISTED = "whitelisted"
    REJECTED = "rejected"


class RebateType(StrEnum):
    MEME = "meme"
    CARD = "card"
    FUTURE = "future"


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


class WhitelistInfo(BaseModel):
    """Data collected during the whitelist flow (confirmed → whitelisted)."""

    referral_code: str | None = None
    wallet_id: str | None = None
    rebate_type: list[RebateType] | None = None
    meme_rebate_rate: float | None = Field(None, ge=0)
    futures_rebate_rate: float | None = Field(None, ge=0)
    card_vip_type: str | None = None
    whitelisted_date: date | None = None


class WhitelistStatusUpdate(BaseModel):
    """Transition to whitelisted status with whitelist data."""

    referral_code: str | None = None
    wallet_id: str | None = None
    rebate_type: list[RebateType] | None = None
    meme_rebate_rate: float | None = Field(None, ge=0)
    futures_rebate_rate: float | None = Field(None, ge=0)
    card_vip_type: str | None = None
    whitelisted_date: date | None = None


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class CollaborationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID
    campaign_id: UUID | None = None
    kol_id: UUID
    assigned_bd: UUID | None = None
    status: CollaborationStatus
    agreed_price: float | None = None
    contract_notes: str | None = None
    publish_deadline: datetime | None = None
    kol_name: str | None = None
    kol_region: str | None = None
    assigned_bd_name: str | None = None
    campaign_name: str | None = None
    links: list[CampaignLinkResponse] = Field(default_factory=list, validation_alias="campaign_links")
    # Whitelist fields
    referral_code: str | None = None
    wallet_id: str | None = None
    rebate_type: list[str] | None = None
    meme_rebate_rate: float | None = None
    futures_rebate_rate: float | None = None
    card_vip_type: str | None = None
    whitelisted_date: date | None = None
    created_at: datetime
    updated_at: datetime | None = None
