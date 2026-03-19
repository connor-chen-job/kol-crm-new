"""Crawler job management endpoints."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_active_user
from app.models.crawl_job import CrawlJob, CrawlJobStatus
from app.models.kol import PlatformType
from app.models.user import User
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.crawl_job import CrawlJobCreate, CrawlJobResponse
from app.utils.pagination import paginate

router = APIRouter()


@router.post("/jobs", response_model=CrawlJobResponse, status_code=201)
async def trigger_crawl_job(
    data: CrawlJobCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> CrawlJob:
    """Trigger a new crawl job."""
    # Validate platform
    try:
        platform_enum = PlatformType(data.platform)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid platform: {data.platform}. "
            f"Valid platforms: {[p.value for p in PlatformType]}",
        )

    job = CrawlJob(
        platform=platform_enum,
        query_params=data.query_params,
        status=CrawlJobStatus.pending,
    )
    db.add(job)
    await db.flush()
    await db.refresh(job)
    return job


@router.get("/jobs", response_model=PaginatedResponse[CrawlJobResponse])
async def list_crawl_jobs(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> PaginatedResponse:
    """List recent crawl jobs, paginated."""
    query = select(CrawlJob).order_by(CrawlJob.created_at.desc())
    return await paginate(db, query, page, page_size)


@router.get("/jobs/{job_id}", response_model=CrawlJobResponse)
async def get_crawl_job(
    job_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> CrawlJob:
    """Get crawl job detail."""
    result = await db.execute(select(CrawlJob).where(CrawlJob.id == job_id))
    job = result.scalar_one_or_none()
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Crawl job not found"
        )
    return job


@router.post("/jobs/{job_id}/cancel", response_model=CrawlJobResponse)
async def cancel_crawl_job(
    job_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> CrawlJob:
    """Cancel a pending or running crawl job."""
    result = await db.execute(select(CrawlJob).where(CrawlJob.id == job_id))
    job = result.scalar_one_or_none()
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Crawl job not found"
        )

    if job.status not in (CrawlJobStatus.pending, CrawlJobStatus.running):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel a job with status '{job.status.value}'. "
            "Only pending or running jobs can be cancelled.",
        )

    job.status = CrawlJobStatus.failed
    job.error_message = "Cancelled by user"
    job.finished_at = datetime.now(timezone.utc)
    await db.flush()
    await db.refresh(job)
    return job
