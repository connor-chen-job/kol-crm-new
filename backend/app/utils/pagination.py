"""Generic pagination utility for SQLAlchemy async queries."""

from __future__ import annotations

from typing import Any, Sequence, TypeVar

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.common import PaginatedResponse

T = TypeVar("T")


async def paginate(
    db: AsyncSession,
    query: Select,
    page: int = 1,
    page_size: int = 20,
    *,
    response_schema: type | None = None,
) -> PaginatedResponse:
    """Execute *query* with pagination and return a ``PaginatedResponse``.

    Parameters
    ----------
    db:
        Async database session.
    query:
        A SQLAlchemy ``select()`` statement (un-executed).
    page:
        1-based page number.
    page_size:
        Number of items per page.
    response_schema:
        Optional Pydantic model to coerce each row into.  When ``None`` the
        raw ORM objects are returned inside ``items``.
    """
    page = max(1, page)
    page_size = max(1, min(page_size, 100))

    # --- total count ---
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total: int = total_result.scalar_one()

    # --- paginated items ---
    offset = (page - 1) * page_size
    paginated_query = query.offset(offset).limit(page_size)
    result = await db.execute(paginated_query)
    rows: Sequence[Any] = result.scalars().all()

    if response_schema is not None:
        items = [response_schema.model_validate(row) for row in rows]
    else:
        items = list(rows)

    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )
