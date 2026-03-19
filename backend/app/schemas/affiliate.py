from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------


class AffiliateCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    region_id: int | None = None
    contact_info: dict = Field(default_factory=dict)
    notes: str | None = None


class AffiliateUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    region_id: int | None = None
    contact_info: dict | None = None
    notes: str | None = None


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class AffiliateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    region_id: int | None = None
    contact_info: dict
    notes: str | None = None
    created_at: datetime
    updated_at: datetime | None = None
