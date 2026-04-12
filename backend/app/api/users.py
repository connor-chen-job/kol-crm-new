"""User management endpoints (admin only for most operations)."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_active_user, require_role
from app.models.user import User, UserRole
from app.schemas.common import PaginatedResponse
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.auth_service import get_password_hash
from app.utils.pagination import paginate

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse[UserResponse],
    dependencies=[Depends(require_role("admin"))],
)
@router.get(
    "/",
    response_model=PaginatedResponse[UserResponse],
    dependencies=[Depends(require_role("admin"))],
    include_in_schema=False,
)
async def list_users(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> PaginatedResponse:
    """List all users (admin only, paginated)."""
    query = select(User).where(User.deleted_at.is_(None)).order_by(User.created_at.desc())
    return await paginate(db, query, page, page_size)


@router.get("/bd-search", response_model=list[UserResponse])
async def search_bds(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    keyword: str | None = Query(None),
) -> list[User]:
    """Search BD users (by name/email).

    Returns users that the current user can assign as BD on a KOL:
    - admin / regional_manager: any BD or other manager in the org
    - payfi_bd / trading_bd: only themselves
    """
    from sqlalchemy import or_

    # Non-managers can only see themselves
    if current_user.role not in (UserRole.admin, UserRole.regional_manager):
        return [current_user]

    query = (
        select(User).where(User.deleted_at.is_(None), User.is_active.is_(True)).order_by(User.full_name.asc()).limit(50)
    )

    if keyword:
        pattern = f"%{keyword}%"
        query = query.where(or_(User.full_name.ilike(pattern), User.email.ilike(pattern)))

    result = await db.execute(query)
    return list(result.scalars().all())


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role("admin"))],
)
async def create_user(
    data: UserCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Create a new user (admin only)."""
    # Check for duplicate email
    existing = await db.execute(select(User).where(User.email == data.email))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )

    # Map schema role to model role
    try:
        model_role = UserRole(data.role.value)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role: {data.role.value}",
        )

    if model_role != UserRole.admin and not data.region_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="region_id is required for non-admin roles",
        )

    user = User(
        email=data.email,
        hashed_password=get_password_hash(data.password),
        full_name=data.full_name,
        role=model_role,
        region_id=data.region_id,
        can_view_all_kols=data.can_view_all_kols,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> User:
    """Get user detail. Any authenticated user can view profiles."""
    result = await db.execute(select(User).where(User.id == user_id, User.deleted_at.is_(None)))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_role("admin"))],
    include_in_schema=False,
)
@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_role("admin"))],
)
async def update_user(
    user_id: uuid.UUID,
    data: UserUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Update a user (admin only)."""
    result = await db.execute(select(User).where(User.id == user_id, User.deleted_at.is_(None)))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    update_data = data.model_dump(exclude_unset=True)

    # Handle email change — check for duplicates
    if "email" in update_data and update_data["email"] is not None and update_data["email"] != user.email:
        dup = await db.execute(select(User).where(User.email == update_data["email"]))
        if dup.scalar_one_or_none() is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists",
            )

    # Handle password change — hash it
    if "password" in update_data and update_data["password"] is not None:
        update_data["hashed_password"] = get_password_hash(update_data.pop("password"))
    else:
        update_data.pop("password", None)

    if "role" in update_data and update_data["role"] is not None:
        try:
            update_data["role"] = UserRole(update_data["role"].value)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid role: {update_data['role']}",
            )

    for field, value in update_data.items():
        setattr(user, field, value)

    await db.flush()
    await db.refresh(user)
    return user


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role("admin"))],
)
async def delete_user(
    user_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    """Soft-delete a user (admin only)."""
    result = await db.execute(select(User).where(User.id == user_id, User.deleted_at.is_(None)))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.deleted_at = datetime.utcnow()
    await db.flush()
