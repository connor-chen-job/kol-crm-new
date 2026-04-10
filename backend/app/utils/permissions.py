"""Role- and region-based access control helpers."""

from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy import Select, literal
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole


def region_filter(query: Select, model, current_user: User) -> Select:
    """Scope *query* to the current user's region unless they are an admin.

    Parameters
    ----------
    query:
        An existing ``select()`` statement.
    model:
        The SQLAlchemy model class that has a ``region_id`` column.
    current_user:
        The authenticated user making the request.

    Returns
    -------
    The (possibly filtered) ``select()`` statement.
    """
    if current_user.role == UserRole.admin or getattr(current_user, "can_view_all_kols", False):
        return query
    if current_user.region_id is not None:
        return query.where(model.region_id == current_user.region_id)
    # Non-admin without a region assignment → return empty result set
    return query.where(literal(False))


async def check_data_access(
    db: AsyncSession,
    model,
    record_id: uuid.UUID,
    current_user: User,
) -> object:
    """Load a record and verify the current user is allowed to access it.

    Admins may access any record.  Other roles may only access records whose
    ``region_id`` matches their own.

    Returns the loaded ORM instance, or raises ``404`` / ``403``.
    """
    from sqlalchemy import select

    stmt = select(model).where(model.id == record_id)
    if hasattr(model, "deleted_at"):
        stmt = stmt.where(model.deleted_at.is_(None))
    result = await db.execute(stmt)
    record = result.scalar_one_or_none()

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{model.__name__} not found",
        )

    if current_user.role != UserRole.admin and not getattr(current_user, "can_view_all_kols", False):
        record_region = getattr(record, "region_id", None)
        if current_user.region_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this record",
            )
        if record_region is not None and record_region != current_user.region_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this record",
            )

    return record
