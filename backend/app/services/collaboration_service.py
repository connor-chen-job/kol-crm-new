"""Collaboration service layer — CRUD, status transitions, whitelist, link management."""

from __future__ import annotations

import uuid
from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.campaign import CampaignLink
from app.models.collaboration import Collaboration, CollaborationStatus
from app.models.kol import KOL, PlatformType
from app.models.user import User
from app.schemas.campaign import CampaignLinkCreate
from app.schemas.collaboration import (
    CollaborationCreate,
    CollaborationUpdate,
    WhitelistStatusUpdate,
)
from app.utils.pagination import paginate

# ---------------------------------------------------------------------------
# Allowed status transitions
# ---------------------------------------------------------------------------

ALLOWED_TRANSITIONS: dict[CollaborationStatus, list[CollaborationStatus]] = {
    CollaborationStatus.yet_assigned_bd: [
        CollaborationStatus.assigned_bd,
        CollaborationStatus.rejected,
    ],
    CollaborationStatus.assigned_bd: [
        CollaborationStatus.contacted,
        CollaborationStatus.rejected,
    ],
    CollaborationStatus.contacted: [
        CollaborationStatus.responded,
        CollaborationStatus.rejected,
    ],
    CollaborationStatus.responded: [
        CollaborationStatus.confirmed,
        CollaborationStatus.rejected,
    ],
    CollaborationStatus.confirmed: [
        CollaborationStatus.whitelisted,
        CollaborationStatus.rejected,
    ],
    CollaborationStatus.whitelisted: [],  # terminal
    CollaborationStatus.rejected: [],  # terminal
}


def validate_status_transition(current: CollaborationStatus, target: CollaborationStatus) -> None:
    """Raise 400 if the transition is not allowed."""
    allowed = ALLOWED_TRANSITIONS.get(current, [])
    if target not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Transition from '{current.value}' to '{target.value}' is not allowed. "
                f"Allowed targets: {[s.value for s in allowed]}"
            ),
        )


# ---------------------------------------------------------------------------
# List
# ---------------------------------------------------------------------------


async def get_collaborations(
    db: AsyncSession,
    *,
    current_user: User | None = None,
    campaign_id: uuid.UUID | None = None,
    kol_id: uuid.UUID | None = None,
    status_filter: CollaborationStatus | None = None,
    assigned_bd: uuid.UUID | None = None,
    page: int = 1,
    page_size: int = 20,
):
    from app.utils.permissions import region_filter

    query = (
        select(Collaboration)
        .options(
            selectinload(Collaboration.kol).selectinload(KOL.region),
            selectinload(Collaboration.campaign),
            selectinload(Collaboration.assigned_bd_user),
        )
        .where(Collaboration.deleted_at.is_(None))
        .order_by(Collaboration.created_at.desc())
    )

    # Region scoping via KOL's region_id
    if current_user is not None:
        kol_subquery = region_filter(select(KOL.id), KOL, current_user)
        query = query.where(Collaboration.kol_id.in_(kol_subquery))

    if campaign_id is not None:
        query = query.where(Collaboration.campaign_id == campaign_id)
    if kol_id is not None:
        query = query.where(Collaboration.kol_id == kol_id)
    if status_filter is not None:
        query = query.where(Collaboration.status == status_filter)
    if assigned_bd is not None:
        query = query.where(Collaboration.assigned_bd == assigned_bd)

    paginated = await paginate(db, query, page, page_size)
    for collab in paginated.items:
        _set_display_names(collab)
    return paginated


# ---------------------------------------------------------------------------
# CRUD
# ---------------------------------------------------------------------------


async def create_collaboration(
    db: AsyncSession, data: CollaborationCreate, current_user_id: uuid.UUID
) -> Collaboration:
    existing = await db.execute(
        select(Collaboration).where(
            Collaboration.campaign_id == data.campaign_id,
            Collaboration.kol_id == data.kol_id,
            Collaboration.deleted_at.is_(None),
        )
    )
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=409, detail="A collaboration for this KOL and campaign already exists")

    # If BD is assigned, start at assigned_bd status; otherwise yet_assigned_bd
    initial_status = CollaborationStatus.assigned_bd if data.assigned_bd else CollaborationStatus.yet_assigned_bd

    collab = Collaboration(
        campaign_id=data.campaign_id,
        kol_id=data.kol_id,
        assigned_bd=data.assigned_bd if data.assigned_bd else None,
        status=initial_status,
    )
    db.add(collab)
    await db.flush()
    # Re-query to get eager-loaded relationships for kol_name/campaign_name
    return await get_collaboration(db, collab.id)


async def get_collaboration(db: AsyncSession, collab_id: uuid.UUID) -> Collaboration:
    result = await db.execute(
        select(Collaboration)
        .options(
            selectinload(Collaboration.kol).selectinload(KOL.region),
            selectinload(Collaboration.campaign),
            selectinload(Collaboration.assigned_bd_user),
        )
        .where(
            Collaboration.id == collab_id,
            Collaboration.deleted_at.is_(None),
        )
    )
    collab = result.scalar_one_or_none()
    if collab is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collaboration not found",
        )
    _set_display_names(collab)
    return collab


def _set_display_names(collab: Collaboration) -> None:
    """Populate kol_name/campaign_name/kol_region/assigned_bd_name from loaded relationships."""
    collab.kol_name = collab.kol.name if collab.kol else None
    # Display the region's human name (or code), not the UUID
    if collab.kol and collab.kol.region:
        collab.kol_region = collab.kol.region.name or collab.kol.region.code
    else:
        collab.kol_region = None
    collab.assigned_bd_name = collab.assigned_bd_user.full_name if collab.assigned_bd_user else None
    collab.campaign_name = collab.campaign.name if collab.campaign else None


_COLLAB_UPDATABLE_FIELDS = {"assigned_bd", "agreed_price", "contract_notes", "publish_deadline"}


async def update_collaboration(db: AsyncSession, collab_id: uuid.UUID, data: CollaborationUpdate) -> Collaboration:
    collab = await get_collaboration(db, collab_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field in _COLLAB_UPDATABLE_FIELDS:
            setattr(collab, field, value)
    await db.flush()
    # Re-query to get fresh state with eager-loaded relationships
    return await get_collaboration(db, collab_id)


async def transition_status(
    db: AsyncSession,
    collab_id: uuid.UUID,
    target_status: CollaborationStatus,
) -> Collaboration:
    collab = await get_collaboration(db, collab_id)
    validate_status_transition(collab.status, target_status)
    collab.status = target_status
    await db.flush()
    # Re-query to get fresh state with eager-loaded relationships
    return await get_collaboration(db, collab_id)


async def transition_to_whitelisted(
    db: AsyncSession,
    collab_id: uuid.UUID,
    data: WhitelistStatusUpdate,
) -> Collaboration:
    """Transition to whitelisted status and save whitelist data."""
    collab = await get_collaboration(db, collab_id)
    validate_status_transition(collab.status, CollaborationStatus.whitelisted)

    collab.status = CollaborationStatus.whitelisted
    collab.referral_code = data.referral_code
    collab.wallet_id = data.wallet_id
    collab.rebate_type = [r.value for r in data.rebate_type] if data.rebate_type else None
    collab.meme_rebate_rate = data.meme_rebate_rate
    collab.futures_rebate_rate = data.futures_rebate_rate
    collab.card_vip_type = data.card_vip_type
    collab.whitelisted_date = data.whitelisted_date or date.today()

    await db.flush()
    return await get_collaboration(db, collab_id)


# ---------------------------------------------------------------------------
# Campaign links
# ---------------------------------------------------------------------------


async def add_campaign_link(db: AsyncSession, collab_id: uuid.UUID, data: CampaignLinkCreate) -> CampaignLink:
    # Ensure collaboration exists
    await get_collaboration(db, collab_id)

    # Map platform string to enum
    try:
        platform_enum = PlatformType(data.platform)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid platform: {data.platform}",
        )

    link = CampaignLink(
        collaboration_id=collab_id,
        platform=platform_enum,
        url=str(data.url),
        published_at=data.published_at,
    )
    db.add(link)
    await db.flush()
    await db.refresh(link)
    return link


async def get_campaign_links(db: AsyncSession, collab_id: uuid.UUID) -> list[CampaignLink]:
    result = await db.execute(
        select(CampaignLink).where(CampaignLink.collaboration_id == collab_id).order_by(CampaignLink.created_at.desc())
    )
    return list(result.scalars().all())
