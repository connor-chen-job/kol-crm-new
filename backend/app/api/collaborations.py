"""Collaboration management endpoints."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi import status as http_status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_active_user, require_role
from app.models.collaboration import (
    Collaboration,
)
from app.models.collaboration import (
    CollaborationStatus as ModelCollabStatus,
)
from app.models.kol import KOL
from app.models.user import User
from app.schemas.campaign import CampaignLinkCreate, CampaignLinkResponse
from app.schemas.collaboration import (
    CollaborationCreate,
    CollaborationResponse,
    CollaborationStatusUpdate,
    CollaborationUpdate,
    WhitelistStatusUpdate,
)
from app.schemas.common import PaginatedResponse
from app.services import collaboration_service
from app.utils.permissions import check_data_access

router = APIRouter()


async def _check_collab_access(db: AsyncSession, collab_id: uuid.UUID, current_user: User) -> None:
    """Verify the current user has region access to the collaboration's KOL."""
    result = await db.execute(
        select(Collaboration.kol_id).where(
            Collaboration.id == collab_id,
            Collaboration.deleted_at.is_(None),
        )
    )
    row = result.one_or_none()
    if row is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="Collaboration not found",
        )
    await check_data_access(db, KOL, row.kol_id, current_user)


@router.get("", response_model=PaginatedResponse[CollaborationResponse])
@router.get("/", response_model=PaginatedResponse[CollaborationResponse], include_in_schema=False)
async def list_collaborations(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    campaign_id: uuid.UUID | None = Query(None),
    kol_id: uuid.UUID | None = Query(None),
    status: str | None = Query(None),
    assigned_bd: uuid.UUID | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> PaginatedResponse:
    """List collaborations with optional filters."""
    status_filter = None
    if status is not None:
        try:
            status_filter = ModelCollabStatus(status)
        except ValueError:
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail="Invalid status filter",
            )

    return await collaboration_service.get_collaborations(
        db,
        current_user=current_user,
        campaign_id=campaign_id,
        kol_id=kol_id,
        status_filter=status_filter,
        assigned_bd=assigned_bd,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=CollaborationResponse, status_code=201)
async def create_collaboration(
    data: CollaborationCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager", "payfi_bd", "trading_bd"))],
) -> CollaborationResponse:
    """Create a new collaboration."""
    await check_data_access(db, KOL, data.kol_id, current_user)
    return await collaboration_service.create_collaboration(db, data, current_user.id)


@router.get("/{collab_id}", response_model=CollaborationResponse)
async def get_collaboration(
    collab_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> CollaborationResponse:
    """Get collaboration detail with campaign links."""
    await _check_collab_access(db, collab_id, current_user)
    return await collaboration_service.get_collaboration(db, collab_id)


@router.patch("/{collab_id}", response_model=CollaborationResponse)
async def update_collaboration(
    collab_id: uuid.UUID,
    data: CollaborationUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager", "payfi_bd", "trading_bd"))],
) -> CollaborationResponse:
    """Update collaboration fields (excluding status)."""
    await _check_collab_access(db, collab_id, current_user)
    return await collaboration_service.update_collaboration(db, collab_id, data)


@router.patch("/{collab_id}/status", response_model=CollaborationResponse)
async def transition_collaboration_status(
    collab_id: uuid.UUID,
    body: CollaborationStatusUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager", "payfi_bd", "trading_bd"))],
) -> CollaborationResponse:
    """Transition collaboration status with validation of allowed transitions."""
    await _check_collab_access(db, collab_id, current_user)
    try:
        target = ModelCollabStatus(body.status.value)
    except ValueError:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="Invalid target status",
        )
    return await collaboration_service.transition_status(db, collab_id, target)


@router.post("/{collab_id}/whitelist", response_model=CollaborationResponse)
async def whitelist_collaboration(
    collab_id: uuid.UUID,
    data: WhitelistStatusUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager", "payfi_bd", "trading_bd"))],
) -> CollaborationResponse:
    """Transition collaboration to whitelisted status with whitelist data collection."""
    await _check_collab_access(db, collab_id, current_user)
    return await collaboration_service.transition_to_whitelisted(db, collab_id, data)


@router.post(
    "/{collab_id}/links",
    response_model=CampaignLinkResponse,
    status_code=201,
)
async def add_campaign_link(
    collab_id: uuid.UUID,
    data: CampaignLinkCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("admin", "regional_manager", "payfi_bd", "trading_bd"))],
) -> CampaignLinkResponse:
    """Attach a campaign link to a collaboration."""
    await _check_collab_access(db, collab_id, current_user)
    return await collaboration_service.add_campaign_link(db, collab_id, data)


@router.get("/{collab_id}/links", response_model=list[CampaignLinkResponse])
async def list_campaign_links(
    collab_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> list[CampaignLinkResponse]:
    """List campaign links for a collaboration with their metrics."""
    await _check_collab_access(db, collab_id, current_user)
    return await collaboration_service.get_campaign_links(db, collab_id)
