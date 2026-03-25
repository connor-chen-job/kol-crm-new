"""Reporting and analytics endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import require_role
from app.models.user import User
from app.services import report_service

router = APIRouter()


@router.get("/dashboard")
@router.get("/overview")
async def dashboard(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[
        User, Depends(require_role("admin", "regional_manager"))
    ],
) -> dict:
    """Get aggregated dashboard statistics (admin/manager only)."""
    return await report_service.dashboard_stats(db)


@router.get("/kol-performance")
@router.get("/kol-ranking")
async def kol_performance(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[
        User, Depends(require_role("admin", "regional_manager"))
    ],
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0, le=10000),
) -> list[dict]:
    """Get KOL performance ranking by engagement metrics (admin/manager only)."""
    return await report_service.kol_performance_ranking(
        db, limit=limit, offset=offset
    )


@router.get("/campaign-summary")
async def campaign_summary(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[
        User, Depends(require_role("admin", "regional_manager"))
    ],
) -> list[dict]:
    """Get campaign ROI overview with aggregated metrics (admin/manager only)."""
    return await report_service.campaign_summary(db)
