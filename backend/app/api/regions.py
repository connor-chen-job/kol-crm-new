"""Region management endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_active_user, require_role
from app.models.region import Region
from app.models.user import User
from app.schemas.region import RegionCreate, RegionResponse

router = APIRouter()


@router.get("", response_model=list[RegionResponse])
@router.get("/", response_model=list[RegionResponse], include_in_schema=False)
async def list_regions(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> list[Region]:
    """List all regions."""
    result = await db.execute(select(Region).order_by(Region.name))
    return list(result.scalars().all())


@router.post(
    "",
    response_model=RegionResponse,
    status_code=201,
    dependencies=[Depends(require_role("admin"))],
)
async def create_region(
    data: RegionCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Region:
    """Create a new region (admin only)."""
    # Check for duplicate code
    existing = await db.execute(
        select(Region).where(Region.code == data.code)
    )
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Region with code '{data.code}' already exists",
        )

    region = Region(name=data.name, code=data.code)
    db.add(region)
    await db.flush()
    await db.refresh(region)
    return region
