"""KOL management endpoints."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_active_user, require_role
from app.models.kol import KOL
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.kol import (
    KOLCreate,
    KOLFilter,
    KOLPlatformCreate,
    KOLPlatformResponse,
    KOLResponse,
    KOLUpdate,
    Platform,
)
from app.services import kol_service
from app.utils.permissions import check_data_access

router = APIRouter()


@router.get("", response_model=PaginatedResponse[KOLResponse])
@router.get("/", response_model=PaginatedResponse[KOLResponse], include_in_schema=False)
async def list_kols(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    region_id: uuid.UUID | None = Query(None),
    tags: list[str] | None = Query(None),
    min_followers: int | None = Query(None, ge=0),
    max_followers: int | None = Query(None, ge=0),
    min_engagement: float | None = Query(None, ge=0.0),
    max_engagement: float | None = Query(None, ge=0.0),
    min_score: float | None = Query(None, ge=0.0, le=100.0),
    max_score: float | None = Query(None, ge=0.0, le=100.0),
    platform: Platform | None = Query(None),
    keyword: str | None = Query(None),
    collab_status: str | None = Query(None),
    assigned_bd: str | None = Query(None),
) -> PaginatedResponse:
    """List KOLs with optional filters, paginated."""
    filters = KOLFilter(
        region_id=region_id,
        tags=tags,
        min_followers=min_followers,
        max_followers=max_followers,
        min_engagement=min_engagement,
        max_engagement=max_engagement,
        min_score=min_score,
        max_score=max_score,
        platform=platform,
        keyword=keyword,
        collab_status=collab_status,
        assigned_bd=assigned_bd,
    )
    return await kol_service.get_kols(db, current_user, filters, page, page_size)


@router.post(
    "",
    response_model=KOLResponse,
    status_code=201,
    dependencies=[Depends(require_role("admin", "regional_manager", "payfi_bd", "trading_bd"))],
)
async def create_kol(
    data: KOLCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> KOLResponse:
    """Create a new KOL."""
    return await kol_service.create_kol(db, data)


@router.get("/export")
async def export_kols(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager"))],
) -> StreamingResponse:
    """Export KOLs as CSV."""
    csv_content = await kol_service.export_kols_csv(db, current_user)
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=kols_export.csv"},
    )


@router.get("/{kol_id}", response_model=KOLResponse)
async def get_kol(
    kol_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> KOLResponse:
    """Get KOL detail with platform information."""
    await check_data_access(db, KOL, kol_id, current_user)
    return await kol_service.get_kol(db, kol_id)


@router.patch("/{kol_id}", response_model=KOLResponse)
async def update_kol(
    kol_id: uuid.UUID,
    data: KOLUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager", "payfi_bd", "trading_bd"))],
) -> KOLResponse:
    """Update a KOL."""
    await check_data_access(db, KOL, kol_id, current_user)
    return await kol_service.update_kol(db, kol_id, data)


@router.delete("/{kol_id}", status_code=204)
async def delete_kol(
    kol_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager"))],
) -> None:
    """Soft-delete a KOL."""
    await check_data_access(db, KOL, kol_id, current_user)
    await kol_service.delete_kol(db, kol_id)


@router.post(
    "/{kol_id}/platforms",
    response_model=KOLPlatformResponse,
    status_code=201,
)
async def add_platform(
    kol_id: uuid.UUID,
    data: KOLPlatformCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager", "payfi_bd", "trading_bd"))],
) -> KOLPlatformResponse:
    """Add a platform to a KOL."""
    await check_data_access(db, KOL, kol_id, current_user)
    return await kol_service.add_platform(db, kol_id, data)


@router.delete("/{kol_id}/platforms/{platform_id}", status_code=204)
async def remove_platform(
    kol_id: uuid.UUID,
    platform_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager", "payfi_bd", "trading_bd"))],
) -> None:
    """Remove a platform from a KOL."""
    await check_data_access(db, KOL, kol_id, current_user)
    await kol_service.remove_platform(db, kol_id, platform_id)
