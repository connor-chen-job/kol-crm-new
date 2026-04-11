from datetime import datetime
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class Platform(StrEnum):
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    INSTAGRAM = "instagram"
    TWITTER = "twitter"
    TELEGRAM = "telegram"
    DISCORD = "discord"
    FACEBOOK = "facebook"
    TWITCH = "twitch"
    BILIBILI = "bilibili"
    OTHER = "other"


# ---------------------------------------------------------------------------
# KOL Platform
# ---------------------------------------------------------------------------


class KOLPlatformCreate(BaseModel):
    platform: Platform
    handle: str = Field(..., min_length=1, max_length=255)
    url: str | None = None
    followers: int | None = None
    engagement_rate: float | None = None


class KOLPlatformResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str | UUID
    kol_id: str | UUID
    platform: str
    handle: str
    url: str | None = None
    followers: int | None = None
    engagement_rate: float | None = None
    last_post_time: datetime | None = None
    avg_views_7d: int | None = None
    avg_likes_7d: int | None = None
    avg_retweets_7d: int | None = None
    last_scraped_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @field_serializer("id", "kol_id")
    def serialize_uuid(self, v):
        return str(v) if v else None


# ---------------------------------------------------------------------------
# KOL Request schemas
# ---------------------------------------------------------------------------


class KOLCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    contact_person: str = Field(default="", max_length=255)
    contact_info: dict = Field(default_factory=dict)
    region_id: str | UUID | None = None
    tags: list[str] = Field(default_factory=list)
    pricing: dict = Field(default_factory=dict)
    notes: str | None = None
    source: str | None = None


class KOLUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    contact_person: str | None = Field(None, max_length=255)
    contact_info: dict | None = None
    region_id: str | UUID | None = None
    tags: list[str] | None = None
    pricing: dict | None = None
    notes: str | None = None
    created_at: datetime | None = None


# ---------------------------------------------------------------------------
# KOL Response schemas
# ---------------------------------------------------------------------------


class KOLResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str | UUID
    name: str
    contact_person: str | None = None
    contact_info: dict | None = None
    region_id: str | UUID | None = None
    tags: list[str] | None = None
    pricing: dict | None = None
    notes: str | None = None
    quality_score: float | None = None
    source: str | None = None
    platforms: list[KOLPlatformResponse] = Field(default_factory=list)
    latest_collab_status: str | None = None
    assigned_bd_name: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @field_serializer("id", "region_id")
    def serialize_uuid(self, v):
        return str(v) if v else None


class KOLListResponse(BaseModel):
    """KOL representation for list views, includes platform data."""

    model_config = ConfigDict(from_attributes=True)

    id: str | UUID
    name: str
    contact_person: str | None = None
    region_id: str | UUID | None = None
    tags: list[str] | None = None
    quality_score: float | None = None
    source: str | None = None
    platforms: list[KOLPlatformResponse] = Field(default_factory=list)
    latest_collab_status: str | None = None
    assigned_bd_name: str | None = None
    created_at: datetime | None = None

    @field_serializer("id", "region_id")
    def serialize_uuid(self, v):
        return str(v) if v else None


# ---------------------------------------------------------------------------
# KOL Filter schema
# ---------------------------------------------------------------------------


class KOLFilter(BaseModel):
    region_id: str | UUID | None = None
    tags: list[str] | None = None
    min_followers: int | None = Field(None, ge=0)
    max_followers: int | None = Field(None, ge=0)
    min_engagement: float | None = Field(None, ge=0.0)
    max_engagement: float | None = Field(None, ge=0.0)
    min_score: float | None = Field(None, ge=0.0, le=100.0)
    max_score: float | None = Field(None, ge=0.0, le=100.0)
    platform: Platform | None = None
    keyword: str | None = None
    collab_status: str | None = None
    assigned_bd: str | None = None
