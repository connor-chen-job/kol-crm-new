"""Campaign service layer — CRUD and report generation."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.campaign import Campaign, CampaignLink, CampaignStatus, LinkMetrics
from app.models.collaboration import Collaboration
from app.models.user import User, UserRole
from app.schemas.campaign import CampaignCreate, CampaignUpdate
from app.utils.pagination import paginate


# ---------------------------------------------------------------------------
# List
# ---------------------------------------------------------------------------


async def get_campaigns(
    db: AsyncSession,
    current_user: User,
    page: int = 1,
    page_size: int = 20,
):
    query = (
        select(Campaign)
        .where(Campaign.deleted_at.is_(None))
        .order_by(Campaign.created_at.desc())
    )
    # Non-admin users only see campaigns they created or that have collaborations
    # involving KOLs in their region
    if current_user.role != UserRole.admin:
        from app.models.kol import KOL
        from app.utils.permissions import region_filter
        kol_subquery = region_filter(select(KOL.id), KOL, current_user)
        collab_campaign_ids = (
            select(Collaboration.campaign_id)
            .where(Collaboration.kol_id.in_(kol_subquery))
        )
        query = query.where(
            (Campaign.created_by == current_user.id) | Campaign.id.in_(collab_campaign_ids)
        )
    paginated = await paginate(db, query, page, page_size)

    # Populate collaboration_count for each campaign
    if paginated.items:
        campaign_ids = [c.id for c in paginated.items]
        count_result = await db.execute(
            select(
                Collaboration.campaign_id,
                func.count(Collaboration.id).label("cnt"),
            )
            .where(
                Collaboration.campaign_id.in_(campaign_ids),
                Collaboration.deleted_at.is_(None),
            )
            .group_by(Collaboration.campaign_id)
        )
        count_map = {row.campaign_id: row.cnt for row in count_result.all()}
        for campaign in paginated.items:
            campaign.collaboration_count = count_map.get(campaign.id, 0)

    return paginated


# ---------------------------------------------------------------------------
# CRUD
# ---------------------------------------------------------------------------


async def create_campaign(
    db: AsyncSession, data: CampaignCreate, current_user: User
) -> Campaign:
    campaign = Campaign(
        name=data.name,
        description=data.description,
        start_date=data.start_date,
        end_date=data.end_date,
        budget=float(data.budget),
        created_by=current_user.id,
    )
    db.add(campaign)
    await db.flush()
    await db.refresh(campaign)
    return campaign


async def get_campaign(db: AsyncSession, campaign_id: uuid.UUID) -> Campaign:
    result = await db.execute(
        select(Campaign).where(
            Campaign.id == campaign_id,
            Campaign.deleted_at.is_(None),
        )
    )
    campaign = result.scalar_one_or_none()
    if campaign is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found"
        )

    # Populate collaboration_count
    count_result = await db.execute(
        select(func.count(Collaboration.id)).where(
            Collaboration.campaign_id == campaign_id,
            Collaboration.deleted_at.is_(None),
        )
    )
    campaign.collaboration_count = count_result.scalar_one()

    return campaign


_CAMPAIGN_UPDATABLE_FIELDS = {"name", "description", "start_date", "end_date", "budget", "status"}


# ---------------------------------------------------------------------------
# Allowed status transitions
# ---------------------------------------------------------------------------

CAMPAIGN_ALLOWED_TRANSITIONS: dict[CampaignStatus, list[CampaignStatus]] = {
    CampaignStatus.draft: [CampaignStatus.active],
    CampaignStatus.active: [CampaignStatus.completed],
    CampaignStatus.completed: [CampaignStatus.archived],
    CampaignStatus.archived: [],
}


def _validate_campaign_status_transition(
    current: CampaignStatus, target: CampaignStatus
) -> None:
    """Raise 400 if the transition is not allowed."""
    allowed = CAMPAIGN_ALLOWED_TRANSITIONS.get(current, [])
    if target not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Transition from '{current.value}' to '{target.value}' is not allowed. "
                f"Allowed targets: {[s.value for s in allowed]}"
            ),
        )


async def update_campaign(
    db: AsyncSession, campaign_id: uuid.UUID, data: CampaignUpdate
) -> Campaign:
    campaign = await get_campaign(db, campaign_id)
    update_data = data.model_dump(exclude_unset=True)

    # Validate status transition before applying updates
    if "status" in update_data:
        _validate_campaign_status_transition(campaign.status, update_data["status"])

    for field, value in update_data.items():
        if field in _CAMPAIGN_UPDATABLE_FIELDS:
            setattr(campaign, field, value)
    await db.flush()
    await db.refresh(campaign)
    return campaign


# ---------------------------------------------------------------------------
# Report — aggregate metrics across a campaign's collaborations
# ---------------------------------------------------------------------------


async def generate_report(db: AsyncSession, campaign_id: uuid.UUID) -> dict:
    """Return aggregated metrics for every collaboration in the campaign."""
    campaign = await get_campaign(db, campaign_id)

    # Aggregate link metrics across all collaborations for this campaign
    result = await db.execute(
        select(
            func.count(func.distinct(Collaboration.id)).label("collaboration_count"),
            func.count(func.distinct(CampaignLink.id)).label("link_count"),
            func.coalesce(func.sum(LinkMetrics.views), 0).label("total_views"),
            func.coalesce(func.sum(LinkMetrics.likes), 0).label("total_likes"),
            func.coalesce(func.sum(LinkMetrics.comments), 0).label("total_comments"),
            func.coalesce(func.sum(LinkMetrics.shares), 0).label("total_shares"),
            func.avg(LinkMetrics.engagement_rate).label("avg_engagement_rate"),
        )
        .select_from(Collaboration)
        .outerjoin(CampaignLink, CampaignLink.collaboration_id == Collaboration.id)
        .outerjoin(LinkMetrics, LinkMetrics.campaign_link_id == CampaignLink.id)
        .where(
            Collaboration.campaign_id == campaign_id,
            Collaboration.deleted_at.is_(None),
        )
    )
    row = result.one()

    # Total spend across collaborations
    spend_result = await db.execute(
        select(func.coalesce(func.sum(Collaboration.agreed_price), 0))
        .where(
            Collaboration.campaign_id == campaign_id,
            Collaboration.deleted_at.is_(None),
        )
    )
    total_spend = float(spend_result.scalar_one())

    return {
        "campaign_id": str(campaign.id),
        "campaign_name": campaign.name,
        "status": campaign.status.value if campaign.status else None,
        "budget": float(campaign.budget) if campaign.budget else 0,
        "total_spend": total_spend,
        "collaboration_count": row.collaboration_count,
        "link_count": row.link_count,
        "total_views": int(row.total_views),
        "total_likes": int(row.total_likes),
        "total_comments": int(row.total_comments),
        "total_shares": int(row.total_shares),
        "avg_engagement_rate": (
            round(float(row.avg_engagement_rate), 4)
            if row.avg_engagement_rate
            else None
        ),
    }
