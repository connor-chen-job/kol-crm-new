from datetime import datetime
from enum import Enum

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_serializer, field_validator


class Platform(str, Enum):
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    INSTAGRAM = "instagram"
    TWITTER = "twitter"
    TELEGRAM = "telegram"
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
    url: HttpUrl | None = None


class KOLPlatformResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    kol_id: UUID
    platform: Platform
    handle: str
    url: str | None = None
    followers: int | None = None
    engagement_rate: float | None = None
    last_post_time: datetime | None = None
    avg_views_7d: int | None = None
    avg_likes_7d: int | None = None
    avg_retweets_7d: int | None = None
    last_scraped_at: datetime | None = None
    created_at: datetime
    updated_at: datetime | None = None


# ---------------------------------------------------------------------------
# KOL Request schemas
# ---------------------------------------------------------------------------


class KOLCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    contact_person: str = Field(..., min_length=1, max_length=255)
    contact_info: dict = Field(default_factory=dict)
    region_id: str | UUID | None = None
    tags: list[str] = Field(default_factory=list, max_length=50)
    pricing: dict = Field(default_factory=dict)
    notes: str | None = Field(None, max_length=10000)

    @field_validator("contact_info", "pricing")
    @classmethod
    def validate_dict_size(cls, v: dict) -> dict:
        import json
        if len(json.dumps(v)) > 10000:
            raise ValueError("Object too large (max 10KB serialized)")
        return v

    @field_validator("tags")
    @classmethod
    def validate_tag_items(cls, v: list[str]) -> list[str]:
        for tag in v:
            if len(tag) > 100:
                raise ValueError("Each tag must be 100 characters or less")
        return v


class KOLUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    contact_person: str | None = Field(None, min_length=1, max_length=255)
    contact_info: dict | None = None
    region_id: str | UUID | None = None
    tags: list[str] | None = Field(None, max_length=50)
    pricing: dict | None = None
    notes: str | None = Field(None, max_length=10000)

    @field_validator("contact_info", "pricing")
    @classmethod
    def validate_dict_size(cls, v: dict | None) -> dict | None:
        if v is not None:
            import json
            if len(json.dumps(v)) > 10000:
                raise ValueError("Object too large (max 10KB serialized)")
        return v

    @field_validator("tags")
    @classmethod
    def validate_tag_items(cls, v: list[str] | None) -> list[str] | None:
        if v is not None:
            for tag in v:
                if len(tag) > 100:
                    raise ValueError("Each tag must be 100 characters or less")
        return v


# ---------------------------------------------------------------------------
# KOL Response schemas
# ---------------------------------------------------------------------------


class KOLResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    contact_person: str | None = None
    contact_info: dict | None = None
    region_id: UUID | None = None
    tags: list[str] | None = None
    pricing: dict | None = None
    notes: str | None = None
    quality_score: float | None = None
    source: str | None = None
    platforms: list[KOLPlatformResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime | None = None


class KOLListResponse(BaseModel):
    """KOL representation for list views, includes platform data."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    contact_person: str | None = None
    region_id: UUID | None = None
    tags: list[str] | None = None
    quality_score: float | None = None
    source: str | None = None
    platforms: list[KOLPlatformResponse] = Field(default_factory=list)
    created_at: datetime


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
