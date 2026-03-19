"""User model."""

import enum
import uuid
from datetime import datetime

from sqlalchemy import Boolean, Enum, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class UserRole(str, enum.Enum):
    admin = "admin"
    regional_manager = "regional_manager"
    bd_fulltime = "bd_fulltime"
    bd_parttime = "bd_parttime"


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(
        String(320), unique=True, index=True, nullable=False
    )
    hashed_password: Mapped[str] = mapped_column(String(1024), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role", native_enum=True), nullable=False
    )
    region_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("regions.id"), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now(), nullable=False
    )
    deleted_at: Mapped[datetime | None] = mapped_column(nullable=True)

    # ---- relationships ----
    region: Mapped["Region"] = relationship(  # noqa: F821
        "Region", back_populates="users", lazy="selectin"
    )
    collaborations: Mapped[list["Collaboration"]] = relationship(  # noqa: F821
        "Collaboration", back_populates="assigned_bd_user", lazy="selectin"
    )
    campaigns_created: Mapped[list["Campaign"]] = relationship(  # noqa: F821
        "Campaign", back_populates="creator", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<User {self.email}>"
