"""Campaign, CampaignLink, and LinkMetrics models."""

import enum
import uuid
from datetime import date, datetime

from sqlalchemy import (
    Date,
    Enum,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.kol import PlatformType


class CampaignStatus(str, enum.Enum):
    draft = "draft"
    active = "active"
    completed = "completed"
    archived = "archived"


class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    budget: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    status: Mapped[CampaignStatus] = mapped_column(
        Enum(CampaignStatus, name="campaign_status", native_enum=True),
        nullable=False,
        server_default="draft",
    )
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now(), nullable=False
    )
    deleted_at: Mapped[datetime | None] = mapped_column(nullable=True)

    # ---- relationships ----
    creator: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="campaigns_created", lazy="selectin"
    )
    collaborations: Mapped[list["Collaboration"]] = relationship(  # noqa: F821
        "Collaboration", back_populates="campaign", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Campaign {self.name}>"


class CampaignLink(Base):
    __tablename__ = "campaign_links"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    collaboration_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("collaborations.id", ondelete="CASCADE"),
        nullable=False,
    )
    platform: Mapped[PlatformType] = mapped_column(
        Enum(PlatformType, name="platform_type", native_enum=True, create_type=False),
        nullable=False,
    )
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # ---- relationships ----
    collaboration: Mapped["Collaboration"] = relationship(  # noqa: F821
        "Collaboration", back_populates="campaign_links", lazy="selectin"
    )
    metrics: Mapped[list["LinkMetrics"]] = relationship(
        "LinkMetrics",
        back_populates="campaign_link",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<CampaignLink {self.url[:50]}>"


class LinkMetrics(Base):
    __tablename__ = "link_metrics"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    campaign_link_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("campaign_links.id", ondelete="CASCADE"),
        nullable=False,
    )
    recorded_at: Mapped[datetime] = mapped_column(nullable=False)
    views: Mapped[int | None] = mapped_column(Integer, nullable=True, default=0)
    likes: Mapped[int | None] = mapped_column(Integer, nullable=True, default=0)
    comments: Mapped[int | None] = mapped_column(Integer, nullable=True, default=0)
    shares: Mapped[int | None] = mapped_column(Integer, nullable=True, default=0)
    engagement_rate: Mapped[float | None] = mapped_column(Float, nullable=True)

    # ---- relationships ----
    campaign_link: Mapped["CampaignLink"] = relationship(
        "CampaignLink", back_populates="metrics"
    )

    def __repr__(self) -> str:
        return f"<LinkMetrics link={self.campaign_link_id} at={self.recorded_at}>"
