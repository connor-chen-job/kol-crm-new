"""KOL management endpoints."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_active_user, require_role
from app.models.audit_log import AuditLog
from app.models.collaboration import Collaboration, CollaborationStatus
from app.models.kol import KOL
from app.models.user import User, UserRole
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


class FollowUpStatusUpdate(BaseModel):
    status: str
    assigned_bd: uuid.UUID | None = None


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


@router.delete("/cleanup-all", status_code=200)
async def cleanup_all_kols(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin"))],
    source: str | None = Query(
        None, description="Only delete KOLs from this source (e.g. 'crawler'). Omit to delete all."
    ),
) -> dict:
    """Admin-only: hard-delete KOLs and related data.

    Pass ?source=crawler to only remove crawler-imported data while keeping
    manually created KOLs.
    """
    if source:
        # Delete only KOLs from the specified source + their related records
        kol_ids_q = select(KOL.id).where(KOL.source == source)
        kol_ids = [row[0] for row in (await db.execute(kol_ids_q)).all()]
        if not kol_ids:
            return {"deleted": {}, "message": f"No KOLs with source='{source}'"}
        id_list = ",".join(f"'{uid}'" for uid in kol_ids)
        deleted = {}
        for table, fk in [
            ("collaborations", "kol_id"),
            ("kol_platforms", "kol_id"),
        ]:
            r = await db.execute(text(f"DELETE FROM {table} WHERE {fk} IN ({id_list})"))  # noqa: S608, E501
            deleted[table] = r.rowcount or 0
        r = await db.execute(text(f"DELETE FROM kols WHERE source = '{source}'"))  # noqa: S608
        deleted["kols"] = r.rowcount or 0
    else:
        deleted = {}
        for table in [
            "link_metrics",
            "campaign_links",
            "collaborations",
            "kol_platforms",
            "kols",
        ]:
            result = await db.execute(text(f"DELETE FROM {table}"))  # noqa: S608
            deleted[table] = result.rowcount or 0

    await db.commit()
    return {"deleted": deleted}


@router.get("/{kol_id}", response_model=KOLResponse)
async def get_kol(
    kol_id: uuid.UUID,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> KOLResponse:
    """Get KOL detail with platform information."""
    await check_data_access(db, KOL, kol_id, current_user)
    kol = await kol_service.get_kol(db, kol_id)

    # Snapshot before any DB writes
    can_see_contact = current_user.role in (UserRole.admin, UserRole.regional_manager)
    response = KOLResponse.model_validate(kol)

    # Audit log (use flush, not commit, to avoid expiring ORM objects)
    has_contact = bool(response.contact_info)
    db.add(
        AuditLog(
            user_id=current_user.id,
            user_name=current_user.full_name,
            action="view_kol_detail" if not has_contact else "view_kol_contact",
            target_type="kol",
            target_id=kol_id,
            target_name=response.name,
            details=f"Has contact: {has_contact}. Can see: {can_see_contact}",
            ip_address=request.client.host if request.client else None,
        )
    )
    await db.commit()

    # Mask sensitive contact info for non-admin — on the Pydantic model, NOT the ORM object
    if not can_see_contact and response.contact_info:
        masked = {}
        for key, val in response.contact_info.items():
            if key in ("telegram", "email") and val:
                masked[key] = "******"
            else:
                masked[key] = val
        response.contact_info = masked

    return response


@router.patch("/{kol_id}", response_model=KOLResponse)
async def update_kol(
    kol_id: uuid.UUID,
    data: KOLUpdate,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager", "payfi_bd", "trading_bd"))],
) -> KOLResponse:
    """Update a KOL."""
    await check_data_access(db, KOL, kol_id, current_user)
    result = await kol_service.update_kol(db, kol_id, data)

    changed = [k for k, v in data.model_dump(exclude_unset=True).items() if v is not None]
    log = AuditLog(
        user_id=current_user.id,
        user_name=current_user.full_name,
        action="edit_kol",
        target_type="kol",
        target_id=kol_id,
        target_name=result.name,
        details=f"Updated fields: {', '.join(changed)}",
        ip_address=request.client.host if request.client else None,
    )
    db.add(log)
    await db.commit()

    return result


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


# ---------------------------------------------------------------------------
# Follow-up status (free-form, bypasses collaboration state machine)
# ---------------------------------------------------------------------------


@router.post("/{kol_id}/follow-up-status")
async def set_follow_up_status(
    kol_id: uuid.UUID,
    data: FollowUpStatusUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager", "payfi_bd", "trading_bd"))],
) -> dict:
    """Set the follow-up status on a KOL.

    Bypasses the collaboration state machine — allows direct setting of any
    of the 7 statuses. If no collaboration exists for this KOL, creates a
    placeholder collaboration with the given status.
    """
    await check_data_access(db, KOL, kol_id, current_user)

    try:
        target = CollaborationStatus(data.status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {data.status}")

    # Find latest collaboration for this KOL
    result = await db.execute(
        select(Collaboration)
        .where(Collaboration.kol_id == kol_id, Collaboration.deleted_at.is_(None))
        .order_by(Collaboration.created_at.desc())
        .limit(1)
    )
    collab = result.scalar_one_or_none()

    # Determine assigned BD: explicit from request, or fallback to current user
    bd_id = (
        data.assigned_bd
        if data.assigned_bd
        else (current_user.id if target != CollaborationStatus.yet_assigned_bd else None)
    )

    if collab is None:
        # Create a placeholder collaboration (no campaign)
        collab = Collaboration(
            kol_id=kol_id,
            campaign_id=None,
            assigned_bd=bd_id,
            status=target,
        )
        db.add(collab)
    else:
        collab.status = target
        if data.assigned_bd:
            collab.assigned_bd = data.assigned_bd

    await db.flush()
    await db.commit()
    return {"status": target.value, "collab_id": str(collab.id)}
