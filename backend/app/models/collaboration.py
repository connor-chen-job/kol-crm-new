"""Collaboration model."""

import enum
import uuid
from datetime import datetime

from sqlalchemy import Enum, ForeignKey, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class CollaborationStatus(str, enum.Enum):
    identified = "identified"
    contacted = "contacted"
    negotiating = "negotiating"
    agreed = "agreed"
    content_review = "content_review"
    published = "published"
    paid = "paid"
    cancelled = "cancelled"


class Collaboration(Base):
    __tablename__ = "collaborations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    campaign_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        nullable=False,
    )
    kol_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("kols.id", ondelete="CASCADE"),
        nullable=False,
    )
    assigned_bd: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
    )
    status: Mapped[CollaborationStatus] = mapped_column(
        Enum(CollaborationStatus, name="collaboration_status", native_enum=True),
        nullable=False,
        server_default="identified",
    )
    agreed_price: Mapped[float | None] = mapped_column(
        Numeric(10, 2), nullable=True
    )
    contract_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    publish_deadline: Mapped[datetime | None] = mapped_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now(), nullable=False
    )
    deleted_at: Mapped[datetime | None] = mapped_column(nullable=True)

    # ---- relationships ----
    campaign: Mapped["Campaign"] = relationship(  # noqa: F821
        "Campaign", back_populates="collaborations", lazy="selectin"
    )
    kol: Mapped["KOL"] = relationship(  # noqa: F821
        "KOL", back_populates="collaborations", lazy="selectin"
    )
    assigned_bd_user: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="collaborations", lazy="selectin"
    )
    campaign_links: Mapped[list["CampaignLink"]] = relationship(  # noqa: F821
        "CampaignLink",
        back_populates="collaboration",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Collaboration campaign={self.campaign_id} kol={self.kol_id}>"
