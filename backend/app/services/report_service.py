"""Report service layer — dashboard stats, KOL performance, campaign summary."""

from __future__ import annotations

from sqlalchemy import func, select, case, literal_column
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.campaign import Campaign, CampaignLink, CampaignStatus, LinkMetrics
from app.models.collaboration import Collaboration, CollaborationStatus
from app.models.kol import KOL, KOLPlatform
from app.models.user import User


async def dashboard_stats(db: AsyncSession) -> dict:
    """Return aggregated dashboard statistics."""

    # Total active KOLs
    kol_count_result = await db.execute(
        select(func.count(KOL.id)).where(KOL.deleted_at.is_(None))
    )
    total_kols = kol_count_result.scalar_one()

    # Total active campaigns
    campaign_count_result = await db.execute(
        select(func.count(Campaign.id)).where(Campaign.deleted_at.is_(None))
    )
    total_campaigns = campaign_count_result.scalar_one()

    # Active campaigns (status = active)
    active_campaigns_result = await db.execute(
        select(func.count(Campaign.id)).where(
            Campaign.deleted_at.is_(None),
            Campaign.status == CampaignStatus.active,
        )
    )
    active_campaigns = active_campaigns_result.scalar_one()

    # Total collaborations
    collab_count_result = await db.execute(
        select(func.count(Collaboration.id)).where(
            Collaboration.deleted_at.is_(None)
        )
    )
    total_collaborations = collab_count_result.scalar_one()

    # Collaborations by status
    status_result = await db.execute(
        select(
            Collaboration.status,
            func.count(Collaboration.id).label("count"),
        )
        .where(Collaboration.deleted_at.is_(None))
        .group_by(Collaboration.status)
    )
    collaborations_by_status = {
        row.status.value: row.count for row in status_result.all()
    }

    # Total spend (sum of agreed_price for non-deleted collaborations)
    spend_result = await db.execute(
        select(func.coalesce(func.sum(Collaboration.agreed_price), 0)).where(
            Collaboration.deleted_at.is_(None)
        )
    )
    total_spend = float(spend_result.scalar_one())

    # Total budget across active campaigns
    budget_result = await db.execute(
        select(func.coalesce(func.sum(Campaign.budget), 0)).where(
            Campaign.deleted_at.is_(None),
            Campaign.status == CampaignStatus.active,
        )
    )
    total_budget = float(budget_result.scalar_one())

    return {
        "total_kols": total_kols,
        "total_campaigns": total_campaigns,
        "active_campaigns": active_campaigns,
        "total_collaborations": total_collaborations,
        "collaborations_by_status": collaborations_by_status,
        "total_spend": total_spend,
        "total_budget": total_budget,
    }


async def kol_performance_ranking(
    db: AsyncSession,
    *,
    limit: int = 20,
    offset: int = 0,
) -> list[dict]:
    """Return KOLs ranked by aggregated engagement metrics across their collaborations."""

    query = (
        select(
            KOL.id,
            KOL.name,
            KOL.quality_score,
            func.count(func.distinct(Collaboration.id)).label("collaboration_count"),
            func.count(func.distinct(CampaignLink.id)).label("link_count"),
            func.coalesce(func.sum(LinkMetrics.views), 0).label("total_views"),
            func.coalesce(func.sum(LinkMetrics.likes), 0).label("total_likes"),
            func.coalesce(func.sum(LinkMetrics.comments), 0).label("total_comments"),
            func.coalesce(func.sum(LinkMetrics.shares), 0).label("total_shares"),
            func.avg(LinkMetrics.engagement_rate).label("avg_engagement_rate"),
        )
        .select_from(KOL)
        .outerjoin(Collaboration, Collaboration.kol_id == KOL.id)
        .outerjoin(CampaignLink, CampaignLink.collaboration_id == Collaboration.id)
        .outerjoin(LinkMetrics, LinkMetrics.campaign_link_id == CampaignLink.id)
        .where(KOL.deleted_at.is_(None))
        .group_by(KOL.id, KOL.name, KOL.quality_score)
        .order_by(func.coalesce(func.sum(LinkMetrics.views), 0).desc())
        .offset(offset)
        .limit(limit)
    )

    result = await db.execute(query)
    rows = result.all()

    return [
        {
            "kol_id": str(row.id),
            "kol_name": row.name,
            "quality_score": float(row.quality_score) if row.quality_score else None,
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
        for row in rows
    ]


async def campaign_summary(db: AsyncSession) -> list[dict]:
    """Return campaign ROI overview with aggregated metrics per campaign."""

    query = (
        select(
            Campaign.id,
            Campaign.name,
            Campaign.status,
            Campaign.budget,
            Campaign.start_date,
            Campaign.end_date,
            func.count(func.distinct(Collaboration.id)).label("collaboration_count"),
            func.coalesce(func.sum(Collaboration.agreed_price), 0).label("total_spend"),
            func.coalesce(func.sum(LinkMetrics.views), 0).label("total_views"),
            func.coalesce(func.sum(LinkMetrics.likes), 0).label("total_likes"),
            func.coalesce(func.sum(LinkMetrics.comments), 0).label("total_comments"),
            func.avg(LinkMetrics.engagement_rate).label("avg_engagement_rate"),
        )
        .select_from(Campaign)
        .outerjoin(Collaboration, Collaboration.campaign_id == Campaign.id)
        .outerjoin(CampaignLink, CampaignLink.collaboration_id == Collaboration.id)
        .outerjoin(LinkMetrics, LinkMetrics.campaign_link_id == CampaignLink.id)
        .where(Campaign.deleted_at.is_(None))
        .group_by(
            Campaign.id,
            Campaign.name,
            Campaign.status,
            Campaign.budget,
            Campaign.start_date,
            Campaign.end_date,
        )
        .order_by(Campaign.created_at.desc())
    )

    result = await db.execute(query)
    rows = result.all()

    campaigns = []
    for row in rows:
        budget = float(row.budget) if row.budget else 0
        total_spend = float(row.total_spend)
        total_views = int(row.total_views)
        roi = None
        if total_spend > 0 and total_views > 0:
            roi = round(total_views / total_spend, 2)

        campaigns.append({
            "campaign_id": str(row.id),
            "campaign_name": row.name,
            "status": row.status.value if row.status else None,
            "budget": budget,
            "total_spend": total_spend,
            "budget_utilization": (
                round(total_spend / budget * 100, 1) if budget > 0 else None
            ),
            "collaboration_count": row.collaboration_count,
            "total_views": total_views,
            "total_likes": int(row.total_likes),
            "total_comments": int(row.total_comments),
            "avg_engagement_rate": (
                round(float(row.avg_engagement_rate), 4)
                if row.avg_engagement_rate
                else None
            ),
            "cost_per_view": (
                round(total_spend / total_views, 4)
                if total_views > 0
                else None
            ),
            "roi_views_per_dollar": roi,
            "start_date": row.start_date.isoformat() if row.start_date else None,
            "end_date": row.end_date.isoformat() if row.end_date else None,
        })

    return campaigns
