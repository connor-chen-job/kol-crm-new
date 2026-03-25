"""Campaign management endpoints."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_active_user, require_role
from app.models.user import User
from app.schemas.campaign import CampaignCreate, CampaignResponse, CampaignUpdate
from app.schemas.common import PaginatedResponse
from app.services import campaign_service

router = APIRouter()


@router.get("", response_model=PaginatedResponse[CampaignResponse])
@router.get("/", response_model=PaginatedResponse[CampaignResponse], include_in_schema=False)
async def list_campaigns(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> PaginatedResponse:
    """List campaigns, paginated."""
    return await campaign_service.get_campaigns(db, current_user, page, page_size)


@router.post(
    "",
    response_model=CampaignResponse,
    status_code=201,
)
async def create_campaign(
    data: CampaignCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[
        User, Depends(require_role("admin", "regional_manager"))
    ],
) -> CampaignResponse:
    """Create a new campaign (admin/manager only)."""
    return await campaign_service.create_campaign(db, data, current_user)


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    campaign_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> CampaignResponse:
    """Get campaign detail with collaboration count."""
    return await campaign_service.get_campaign(db, campaign_id)


@router.patch("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: uuid.UUID,
    data: CampaignUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[
        User, Depends(require_role("admin", "regional_manager"))
    ],
) -> CampaignResponse:
    """Update a campaign (admin/manager only)."""
    return await campaign_service.update_campaign(db, campaign_id, data)


@router.get("/{campaign_id}/report")
async def campaign_report(
    campaign_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[
        User, Depends(require_role("admin", "regional_manager"))
    ],
) -> dict:
    """Get aggregated metrics report for a campaign (admin/manager only)."""
    return await campaign_service.generate_report(db, campaign_id)
