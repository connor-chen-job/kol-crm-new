"""KOL and KOLPlatform models."""

import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class KOLSource(str, enum.Enum):
    manual = "manual"
    crawler = "crawler"
    import_ = "import"


class PlatformType(str, enum.Enum):
    twitter = "twitter"
    instagram = "instagram"
    telegram = "telegram"
    youtube = "youtube"
    tiktok = "tiktok"
    facebook = "facebook"
    twitch = "twitch"
    bilibili = "bilibili"
    other = "other"


class KOL(Base):
    __tablename__ = "kols"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    contact_person: Mapped[str] = mapped_column(String(255), nullable=True)
    contact_info: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    region_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("regions.id"), nullable=True
    )
    quality_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    source: Mapped[KOLSource] = mapped_column(
        Enum(KOLSource, name="kol_source", native_enum=True),
        nullable=False,
        server_default="manual",
    )
    tags: Mapped[list[str] | None] = mapped_column(
        ARRAY(String), nullable=True
    )
    pricing: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now(), nullable=False
    )
    deleted_at: Mapped[datetime | None] = mapped_column(nullable=True)

    # ---- relationships ----
    region: Mapped["Region"] = relationship(  # noqa: F821
        "Region", back_populates="kols"
    )
    platforms: Mapped[list["KOLPlatform"]] = relationship(
        "KOLPlatform",
        back_populates="kol",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    collaborations: Mapped[list["Collaboration"]] = relationship(  # noqa: F821
        "Collaboration", back_populates="kol"
    )

    def __repr__(self) -> str:
        return f"<KOL {self.name}>"


class KOLPlatform(Base):
    __tablename__ = "kol_platforms"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    kol_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("kols.id", ondelete="CASCADE"), nullable=False
    )
    platform: Mapped[PlatformType] = mapped_column(
        Enum(PlatformType, name="platform_type", native_enum=True), nullable=False
    )
    handle: Mapped[str] = mapped_column(String(255), nullable=True)
    url: Mapped[str] = mapped_column(String(2048), nullable=True)
    followers: Mapped[int | None] = mapped_column(Integer, nullable=True)
    engagement_rate: Mapped[float | None] = mapped_column(Float, nullable=True)
    last_post_time: Mapped[datetime | None] = mapped_column(nullable=True)
    avg_views_7d: Mapped[int | None] = mapped_column(Integer, nullable=True)
    avg_likes_7d: Mapped[int | None] = mapped_column(Integer, nullable=True)
    avg_retweets_7d: Mapped[int | None] = mapped_column(Integer, nullable=True)
    last_scraped_at: Mapped[datetime | None] = mapped_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # ---- relationships ----
    kol: Mapped["KOL"] = relationship("KOL", back_populates="platforms")

    def __repr__(self) -> str:
        return f"<KOLPlatform {self.platform.value}:{self.handle}>"
