"""Dashboard endpoints — personalised stats for the logged-in user."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_active_user
from app.models.collaboration import Collaboration, CollaborationStatus
from app.models.crawl_job import CrawlJob
from app.models.kol import KOL
from app.models.region import Region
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


@router.get("/weekly-region-stats")
async def weekly_region_stats(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> list[dict]:
    from datetime import date, timedelta

    from sqlalchemy import and_

    from app.models.region import Region

    today = date.today()
    week_start = today - timedelta(days=today.weekday())

    is_admin = current_user.role == UserRole.admin or getattr(current_user, "can_view_all_kols", False)

    # KOLs added this week per region
    kols_q = (
        select(Region.code, Region.name, func.count(KOL.id).label("kols_added"))
        .outerjoin(
            KOL,
            and_(
                KOL.region_id == Region.id,
                KOL.deleted_at.is_(None),
                func.date(KOL.created_at) >= week_start,
            ),
        )
        .group_by(Region.id, Region.code, Region.name)
        .order_by(Region.code)
    )
    if not is_admin and current_user.region_id:
        kols_q = kols_q.where(Region.id == current_user.region_id)

    kols_rows = (await db.execute(kols_q)).all()

    # Followups this week per region
    followups_q = (
        select(Region.code, func.count(Collaboration.id).label("followups"))
        .select_from(Collaboration)
        .join(KOL, Collaboration.kol_id == KOL.id)
        .join(Region, KOL.region_id == Region.id)
        .where(
            Collaboration.deleted_at.is_(None),
            func.date(Collaboration.updated_at) >= week_start,
        )
        .group_by(Region.code)
    )
    if not is_admin and current_user.region_id:
        followups_q = followups_q.where(Region.id == current_user.region_id)

    followup_map = {r.code: r.followups for r in (await db.execute(followups_q)).all()}

    return [
        {
            "region_code": r.code,
            "region_name": r.name,
            "kols_added_this_week": r.kols_added or 0,
            "followups_this_week": followup_map.get(r.code, 0),
        }
        for r in kols_rows
        if (r.kols_added or 0) > 0 or followup_map.get(r.code, 0) > 0
    ]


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


@router.get("/admin-overview")
async def admin_overview(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    period: str = Query("week", pattern="^(week|last_week|month|quarter|all)$"),
) -> dict:
    """Admin-only overview: region stats, BD leaderboard, and status funnel."""
    from datetime import date, timedelta

    if current_user.role not in (UserRole.admin, UserRole.regional_manager):
        raise HTTPException(status_code=403, detail="Admin or regional manager access required")

    is_regional_manager = current_user.role == UserRole.regional_manager
    user_region_id = current_user.region_id if is_regional_manager else None

    # Determine period start/end date
    today = date.today()
    period_end = None  # None means up to now
    if period == "week":
        period_start = today - timedelta(days=today.weekday())
    elif period == "last_week":
        this_monday = today - timedelta(days=today.weekday())
        period_start = this_monday - timedelta(days=7)
        period_end = this_monday
    elif period == "month":
        period_start = today.replace(day=1)
    elif period == "quarter":
        quarter_month = ((today.month - 1) // 3) * 3 + 1
        period_start = today.replace(month=quarter_month, day=1)
    else:
        period_start = None

    # ------------------------------------------------------------------
    # 1) region_stats
    # ------------------------------------------------------------------

    # Total KOLs per region
    total_kols_q = (
        select(Region.id, Region.code, Region.name, func.count(KOL.id).label("total_kols"))
        .outerjoin(KOL, and_(KOL.region_id == Region.id, KOL.deleted_at.is_(None)))
        .group_by(Region.id, Region.code, Region.name)
        .order_by(Region.code)
    )
    if user_region_id:
        total_kols_q = total_kols_q.where(Region.id == user_region_id)
    total_kols_rows = (await db.execute(total_kols_q)).all()
    region_lookup = {r.id: {"code": r.code, "name": r.name, "total_kols": r.total_kols} for r in total_kols_rows}

    # New KOLs in period per region
    new_kols_map: dict = {}
    if period_start is not None:
        new_kols_q = (
            select(KOL.region_id, func.count(KOL.id).label("new_kols"))
            .where(KOL.deleted_at.is_(None), func.date(KOL.created_at) >= period_start)
            .group_by(KOL.region_id)
        )
        if period_end is not None:
            new_kols_q = new_kols_q.where(func.date(KOL.created_at) < period_end)
        new_kols_map = {r.region_id: r.new_kols for r in (await db.execute(new_kols_q)).all()}
    else:
        # "all" — new_kols equals total_kols
        new_kols_map = {rid: info["total_kols"] for rid, info in region_lookup.items()}

    # Followups in period per region (collaborations updated in period)
    followups_map: dict = {}
    followups_q = (
        select(KOL.region_id, func.count(Collaboration.id).label("followups"))
        .select_from(Collaboration)
        .join(KOL, Collaboration.kol_id == KOL.id)
        .where(Collaboration.deleted_at.is_(None))
    )
    if period_start is not None:
        followups_q = followups_q.where(func.date(Collaboration.updated_at) >= period_start)
        if period_end is not None:
            followups_q = followups_q.where(func.date(Collaboration.updated_at) < period_end)
    followups_q = followups_q.group_by(KOL.region_id)
    followups_map = {r.region_id: r.followups for r in (await db.execute(followups_q)).all()}

    # Whitelisted per region
    whitelisted_q = (
        select(KOL.region_id, func.count(Collaboration.id).label("whitelisted"))
        .select_from(Collaboration)
        .join(KOL, Collaboration.kol_id == KOL.id)
        .where(
            Collaboration.deleted_at.is_(None),
            Collaboration.status == CollaborationStatus.whitelisted,
        )
        .group_by(KOL.region_id)
    )
    whitelisted_map = {r.region_id: r.whitelisted for r in (await db.execute(whitelisted_q)).all()}

    # BD count per region
    bd_count_q = (
        select(User.region_id, func.count(User.id).label("bd_count"))
        .where(User.deleted_at.is_(None), User.is_active.is_(True))
        .group_by(User.region_id)
    )
    bd_count_map = {r.region_id: r.bd_count for r in (await db.execute(bd_count_q)).all()}

    region_stats = []
    for rid, info in region_lookup.items():
        total = info["total_kols"]
        whitelisted = whitelisted_map.get(rid, 0)
        region_stats.append(
            {
                "region_code": info["code"],
                "region_name": info["name"],
                "total_kols": total,
                "new_kols": new_kols_map.get(rid, 0),
                "followups": followups_map.get(rid, 0),
                "whitelisted": whitelisted,
                "bd_count": bd_count_map.get(rid, 0),
                "conversion_rate": round(whitelisted / total, 4) if total > 0 else 0,
            }
        )

    # ------------------------------------------------------------------
    # 2) bd_leaderboard
    # ------------------------------------------------------------------

    # Total KOLs per BD (via collaboration assigned_bd)
    bd_totals_q = (
        select(
            User.id,
            User.full_name,
            func.count(func.distinct(Collaboration.kol_id)).label("total_kols"),
        )
        .select_from(User)
        .join(Collaboration, Collaboration.assigned_bd == User.id)
        .where(Collaboration.deleted_at.is_(None), User.deleted_at.is_(None))
        .group_by(User.id, User.full_name)
        .order_by(func.count(func.distinct(Collaboration.kol_id)).desc())
    )
    if user_region_id:
        bd_totals_q = bd_totals_q.where(User.region_id == user_region_id)
    bd_rows = (await db.execute(bd_totals_q)).all()

    bd_ids = [r.id for r in bd_rows]
    bd_info = {r.id: {"name": r.full_name, "total_kols": r.total_kols} for r in bd_rows}

    # Followups in period per BD
    bd_followups_map: dict = {}
    if bd_ids:
        bd_followups_q = select(Collaboration.assigned_bd, func.count(Collaboration.id).label("followups")).where(
            Collaboration.deleted_at.is_(None),
            Collaboration.assigned_bd.in_(bd_ids),
        )
        if period_start is not None:
            bd_followups_q = bd_followups_q.where(func.date(Collaboration.updated_at) >= period_start)
            if period_end is not None:
                bd_followups_q = bd_followups_q.where(func.date(Collaboration.updated_at) < period_end)
        bd_followups_q = bd_followups_q.group_by(Collaboration.assigned_bd)
        bd_followups_map = {r.assigned_bd: r.followups for r in (await db.execute(bd_followups_q)).all()}

    # Whitelisted per BD
    bd_whitelisted_map: dict = {}
    if bd_ids:
        bd_wl_q = (
            select(Collaboration.assigned_bd, func.count(Collaboration.id).label("whitelisted"))
            .where(
                Collaboration.deleted_at.is_(None),
                Collaboration.assigned_bd.in_(bd_ids),
                Collaboration.status == CollaborationStatus.whitelisted,
            )
            .group_by(Collaboration.assigned_bd)
        )
        bd_whitelisted_map = {r.assigned_bd: r.whitelisted for r in (await db.execute(bd_wl_q)).all()}

    bd_leaderboard = [
        {
            "name": info["name"],
            "total_kols": info["total_kols"],
            "followups": bd_followups_map.get(bid, 0),
            "whitelisted": bd_whitelisted_map.get(bid, 0),
        }
        for bid, info in bd_info.items()
    ]

    # ------------------------------------------------------------------
    # 3) status_funnel
    # ------------------------------------------------------------------

    funnel_q = select(Collaboration.status, func.count(Collaboration.id).label("cnt")).where(
        Collaboration.deleted_at.is_(None)
    )
    if user_region_id:
        funnel_q = funnel_q.join(KOL, Collaboration.kol_id == KOL.id).where(KOL.region_id == user_region_id)
    funnel_q = funnel_q.group_by(Collaboration.status)
    funnel_rows = (await db.execute(funnel_q)).all()
    status_funnel = {s.value: 0 for s in CollaborationStatus}
    for row in funnel_rows:
        status_funnel[row.status.value] = row.cnt

    return {
        "region_stats": region_stats,
        "bd_leaderboard": bd_leaderboard,
        "status_funnel": status_funnel,
    }
