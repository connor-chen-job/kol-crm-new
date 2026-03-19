"""Affiliate CRUD endpoints with region filtering."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_active_user
from app.models.affiliate import Affiliate
from app.models.user import User
from app.schemas.affiliate import AffiliateCreate, AffiliateResponse, AffiliateUpdate
from app.schemas.common import PaginatedResponse
from app.utils.pagination import paginate
from app.utils.permissions import region_filter

router = APIRouter()


@router.get("/", response_model=PaginatedResponse[AffiliateResponse])
async def list_affiliates(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    region_id: uuid.UUID | None = Query(None),
) -> PaginatedResponse:
    """List affiliates with optional region filtering, paginated."""
    query = (
        select(Affiliate)
        .where(Affiliate.deleted_at.is_(None))
        .order_by(Affiliate.created_at.desc())
    )

    # Apply role-based region scoping
    query = region_filter(query, Affiliate, current_user)

    # Additional explicit region filter
    if region_id is not None:
        query = query.where(Affiliate.region_id == region_id)

    return await paginate(db, query, page, page_size)


@router.post("/", response_model=AffiliateResponse, status_code=201)
async def create_affiliate(
    data: AffiliateCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> Affiliate:
    """Create a new affiliate."""
    affiliate = Affiliate(
        name=data.name,
        region_id=data.region_id,
        contact_info=data.contact_info,
        notes=data.notes,
    )
    db.add(affiliate)
    await db.flush()
    await db.refresh(affiliate)
    return affiliate


@router.get("/{affiliate_id}", response_model=AffiliateResponse)
async def get_affiliate(
    affiliate_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> Affiliate:
    """Get affiliate detail."""
    result = await db.execute(
        select(Affiliate).where(
            Affiliate.id == affiliate_id,
            Affiliate.deleted_at.is_(None),
        )
    )
    affiliate = result.scalar_one_or_none()
    if affiliate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Affiliate not found"
        )
    return affiliate


@router.patch("/{affiliate_id}", response_model=AffiliateResponse)
async def update_affiliate(
    affiliate_id: uuid.UUID,
    data: AffiliateUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> Affiliate:
    """Update an affiliate."""
    result = await db.execute(
        select(Affiliate).where(
            Affiliate.id == affiliate_id,
            Affiliate.deleted_at.is_(None),
        )
    )
    affiliate = result.scalar_one_or_none()
    if affiliate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Affiliate not found"
        )

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(affiliate, field, value)

    await db.flush()
    await db.refresh(affiliate)
    return affiliate


@router.delete("/{affiliate_id}", status_code=204)
async def delete_affiliate(
    affiliate_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> None:
    """Soft-delete an affiliate."""
    result = await db.execute(
        select(Affiliate).where(
            Affiliate.id == affiliate_id,
            Affiliate.deleted_at.is_(None),
        )
    )
    affiliate = result.scalar_one_or_none()
    if affiliate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Affiliate not found"
        )
    affiliate.deleted_at = datetime.now(timezone.utc)
    await db.flush()
