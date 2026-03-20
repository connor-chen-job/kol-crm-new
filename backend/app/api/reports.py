"""Reporting and analytics endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_active_user
from app.models.user import User
from app.services import report_service

router = APIRouter()


@router.get("/dashboard")
async def dashboard(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> dict:
    """Get aggregated dashboard statistics."""
    return await report_service.dashboard_stats(db)


@router.get("/kol-performance")
async def kol_performance(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> list[dict]:
    """Get KOL performance ranking by engagement metrics."""
    return await report_service.kol_performance_ranking(
        db, limit=limit, offset=offset
    )


@router.get("/campaign-summary")
async def campaign_summary(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> list[dict]:
    """Get campaign ROI overview with aggregated metrics."""
    return await report_service.campaign_summary(db)
