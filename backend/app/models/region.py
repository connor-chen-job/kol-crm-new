"""Region model."""

import uuid
from datetime import datetime

from sqlalchemy import String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Region(Base):
    __tablename__ = "regions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # ---- relationships ----
    users: Mapped[list["User"]] = relationship(  # noqa: F821
        "User", back_populates="region", lazy="selectin"
    )
    kols: Mapped[list["KOL"]] = relationship(  # noqa: F821
        "KOL", back_populates="region", lazy="selectin"
    )
    affiliates: Mapped[list["Affiliate"]] = relationship(  # noqa: F821
        "Affiliate", back_populates="region", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Region {self.code}>"
