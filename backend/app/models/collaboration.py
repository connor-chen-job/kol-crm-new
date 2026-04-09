"""Collaboration model."""

import enum
import uuid
from datetime import date, datetime

from sqlalchemy import Date, Enum, ForeignKey, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class CollaborationStatus(enum.StrEnum):
    yet_assigned_bd = "yet_assigned_bd"
    assigned_bd = "assigned_bd"
    contacted = "contacted"
    responded = "responded"
    confirmed = "confirmed"
    whitelisted = "whitelisted"
    rejected = "rejected"


class RebateType(enum.StrEnum):
    meme = "meme"
    card = "card"
    future = "future"


class Collaboration(Base):
    __tablename__ = "collaborations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        nullable=True,
    )
    kol_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("kols.id", ondelete="CASCADE"),
        nullable=False,
    )
    assigned_bd: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
    )
    status: Mapped[CollaborationStatus] = mapped_column(
        Enum(CollaborationStatus, name="collaboration_status", native_enum=True),
        nullable=False,
        server_default="yet_assigned_bd",
    )
    agreed_price: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    contract_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    publish_deadline: Mapped[datetime | None] = mapped_column(nullable=True)

    # ---- Whitelist fields ----
    referral_code: Mapped[str | None] = mapped_column(String(255), nullable=True)
    wallet_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    rebate_type: Mapped[list[str] | None] = mapped_column(ARRAY(String(50)), nullable=True)
    meme_rebate_rate: Mapped[float | None] = mapped_column(Numeric(8, 4), nullable=True)
    futures_rebate_rate: Mapped[float | None] = mapped_column(Numeric(8, 4), nullable=True)
    card_vip_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    whitelisted_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(nullable=True)

    # ---- relationships ----
    campaign: Mapped["Campaign"] = relationship(  # noqa: F821
        "Campaign", back_populates="collaborations"
    )
    kol: Mapped["KOL"] = relationship(  # noqa: F821
        "KOL", back_populates="collaborations"
    )
    assigned_bd_user: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="collaborations"
    )
    campaign_links: Mapped[list["CampaignLink"]] = relationship(  # noqa: F821
        "CampaignLink",
        back_populates="collaboration",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Collaboration campaign={self.campaign_id} kol={self.kol_id}>"
