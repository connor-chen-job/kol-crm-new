"""Dashboard endpoints — personalised stats for the logged-in user."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_active_user
from app.models.collaboration import Collaboration, CollaborationStatus
from app.models.crawl_job import CrawlJob
from app.models.kol import KOL
from app.models.user import User, UserRole

router = APIRouter()


@router.get("/stats")
async def dashboard_stats(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> dict:
    """Return personalised dashboard statistics for the current user."""
    is_admin = current_user.role == UserRole.admin

    # Total KOLs (admin sees all, others see own region)
    kol_query = select(func.count(KOL.id)).where(KOL.deleted_at.is_(None))
    if not is_admin and current_user.region_id:
        kol_query = kol_query.where(KOL.region_id == current_user.region_id)
    total_kols = (await db.execute(kol_query)).scalar_one()

    # Collaboration stats for this user (BD) or all (admin)
    collab_base = select(
        Collaboration.status,
        func.count(Collaboration.id).label("cnt"),
    ).where(Collaboration.deleted_at.is_(None))

    if not is_admin:
        collab_base = collab_base.where(Collaboration.assigned_bd == current_user.id)

    collab_base = collab_base.group_by(Collaboration.status)
    rows = (await db.execute(collab_base)).all()
    status_map = {r.status.value: r.cnt for r in rows}

    pending = status_map.get("yet_assigned_bd", 0) + status_map.get("assigned_bd", 0)
    in_progress = status_map.get("contacted", 0) + status_map.get("responded", 0) + status_map.get("confirmed", 0)
    completed = status_map.get("whitelisted", 0)
    rejected = status_map.get("rejected", 0)

    result: dict = {
        "my_kols": total_kols,
        "total_kols": total_kols,
        "pending": pending,
        "in_progress": in_progress,
        "completed": completed,
        "rejected": rejected,
        "status_breakdown": status_map,
    }

    # PayFi / Trading BD stats
    payfi_trading_query = select(
        func.count(Collaboration.id).label("total_whitelisted"),
        func.count(Collaboration.id).filter(Collaboration.rebate_type.any("meme")).label("meme_count"),
        func.count(Collaboration.id).filter(Collaboration.rebate_type.any("card")).label("card_count"),
        func.count(Collaboration.id).filter(Collaboration.rebate_type.any("future")).label("future_count"),
        func.avg(Collaboration.meme_rebate_rate).label("avg_meme_rate"),
        func.avg(Collaboration.futures_rebate_rate).label("avg_futures_rate"),
    ).where(
        Collaboration.deleted_at.is_(None),
        Collaboration.status == CollaborationStatus.whitelisted,
    )

    if not is_admin:
        payfi_trading_query = payfi_trading_query.where(Collaboration.assigned_bd == current_user.id)

    pt_row = (await db.execute(payfi_trading_query)).one()
    result["payfi_trading"] = {
        "total_whitelisted": pt_row.total_whitelisted or 0,
        "meme_count": pt_row.meme_count or 0,
        "card_count": pt_row.card_count or 0,
        "future_count": pt_row.future_count or 0,
        "avg_meme_rate": float(pt_row.avg_meme_rate) if pt_row.avg_meme_rate else 0,
        "avg_futures_rate": float(pt_row.avg_futures_rate) if pt_row.avg_futures_rate else 0,
    }

    # Admin-only: crawl jobs count
    if is_admin:
        cj = (await db.execute(select(func.count(CrawlJob.id)))).scalar_one()
        result["crawl_jobs"] = cj

    return result


@router.get("/my-followups")
async def my_followups(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> list[dict]:
    """Return the current user's active follow-up collaborations."""
    active_statuses = [
        CollaborationStatus.yet_assigned_bd,
        CollaborationStatus.assigned_bd,
        CollaborationStatus.contacted,
        CollaborationStatus.responded,
        CollaborationStatus.confirmed,
    ]

    query = (
        select(Collaboration)
        .where(
            Collaboration.deleted_at.is_(None),
            Collaboration.assigned_bd == current_user.id,
            Collaboration.status.in_(active_statuses),
        )
        .order_by(Collaboration.updated_at.desc())
        .limit(20)
    )

    result = await db.execute(query)
    collabs = result.scalars().all()

    # Fetch KOL names in bulk
    kol_ids = [c.kol_id for c in collabs]
    if kol_ids:
        kol_result = await db.execute(select(KOL.id, KOL.name).where(KOL.id.in_(kol_ids)))
        kol_names = {row.id: row.name for row in kol_result.all()}
    else:
        kol_names = {}

    return [
        {
            "kol_id": str(c.kol_id),
            "kol_name": kol_names.get(c.kol_id, "Unknown"),
            "status": c.status.value,
            "last_update": c.updated_at.isoformat() if c.updated_at else "",
        }
        for c in collabs
    ]
