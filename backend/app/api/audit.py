"""Audit log endpoints (admin only)."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, field_serializer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import require_role
from app.models.audit_log import AuditLog
from app.schemas.common import PaginatedResponse
from app.utils.pagination import paginate

router = APIRouter()


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str | UUID
    user_id: str | UUID
    user_name: str
    action: str
    target_type: str
    target_id: str | UUID | None = None
    target_name: str | None = None
    details: str | None = None
    ip_address: str | None = None
    created_at: datetime

    @field_serializer("id", "user_id", "target_id")
    def serialize_uuid(self, v):
        return str(v) if v else None


@router.get(
    "",
    response_model=PaginatedResponse[AuditLogResponse],
    dependencies=[Depends(require_role("admin"))],
)
@router.get(
    "/",
    response_model=PaginatedResponse[AuditLogResponse],
    dependencies=[Depends(require_role("admin"))],
    include_in_schema=False,
)
async def list_audit_logs(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    action: str | None = Query(None),
    target_type: str | None = Query(None),
) -> PaginatedResponse:
    """List audit logs (admin only, newest first)."""
    query = select(AuditLog).order_by(AuditLog.created_at.desc())
    if action:
        query = query.where(AuditLog.action == action)
    if target_type:
        query = query.where(AuditLog.target_type == target_type)
    return await paginate(db, query, page, page_size, response_schema=AuditLogResponse)
