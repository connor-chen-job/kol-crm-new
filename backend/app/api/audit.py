"""Audit log endpoints (admin only)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import require_role
from app.models.audit_log import AuditLog
from app.schemas.common import PaginatedResponse
from app.utils.pagination import paginate

router = APIRouter()


@router.get("", response_model=PaginatedResponse, dependencies=[Depends(require_role("admin"))])
@router.get(
    "/", response_model=PaginatedResponse, dependencies=[Depends(require_role("admin"))], include_in_schema=False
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
    return await paginate(db, query, page, page_size)
