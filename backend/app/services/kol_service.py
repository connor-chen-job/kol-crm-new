"""KOL service layer — CRUD, filtering, platform management, CSV export."""

from __future__ import annotations

import csv
import io
import uuid
from datetime import datetime

import sqlalchemy as sa
from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.collaboration import Collaboration
from app.models.kol import KOL, KOLPlatform, PlatformType
from app.models.user import User
from app.schemas.kol import KOLCreate, KOLFilter, KOLPlatformCreate, KOLUpdate
from app.utils.pagination import paginate
from app.utils.permissions import region_filter

# ---------------------------------------------------------------------------
# Collaboration status helper
# ---------------------------------------------------------------------------


async def _attach_collab_status(db: AsyncSession, kols: list[KOL]) -> None:
    """Batch-query the latest collaboration status and assigned BD name for
    each KOL and set ``latest_collab_status`` and ``assigned_bd_name`` on the
    ORM objects (transient attributes)."""
    if not kols:
        return

    kol_ids = [k.id for k in kols]

    # For each kol_id, get the most recent non-deleted collaboration's status + assigned_bd
    subq = (
        select(
            Collaboration.kol_id,
            Collaboration.status,
            Collaboration.assigned_bd,
        )
        .where(
            Collaboration.deleted_at.is_(None),
            Collaboration.kol_id.in_(kol_ids),
        )
        .order_by(Collaboration.kol_id, Collaboration.updated_at.desc())
        .distinct(Collaboration.kol_id)
        .subquery()
    )

    result = await db.execute(select(subq.c.kol_id, subq.c.status, subq.c.assigned_bd))
    rows = result.all()
    status_map: dict[uuid.UUID, str] = {row.kol_id: row.status for row in rows}
    bd_map: dict[uuid.UUID, uuid.UUID | None] = {row.kol_id: row.assigned_bd for row in rows}

    # Batch-fetch BD user names
    bd_ids = {bid for bid in bd_map.values() if bid is not None}
    bd_name_map: dict[uuid.UUID, str] = {}
    if bd_ids:
        bd_result = await db.execute(select(User.id, User.full_name).where(User.id.in_(bd_ids)))
        bd_name_map = {row.id: row.full_name for row in bd_result.all()}

    for kol in kols:
        status_val = status_map.get(kol.id)
        if status_val is not None:
            kol.latest_collab_status = status_val.value if hasattr(status_val, "value") else str(status_val)
        else:
            kol.latest_collab_status = None

        assigned_bd_id = bd_map.get(kol.id)
        kol.assigned_bd_name = bd_name_map.get(assigned_bd_id) if assigned_bd_id else None


# ---------------------------------------------------------------------------
# List / filter
# ---------------------------------------------------------------------------


async def get_kols(
    db: AsyncSession,
    current_user: User,
    filters: KOLFilter,
    page: int = 1,
    page_size: int = 20,
):
    """Build a dynamic query from *filters* and return paginated results."""
    query = select(KOL).where(KOL.deleted_at.is_(None))

    # Region scoping
    query = region_filter(query, KOL, current_user)

    # --- Dynamic filters ---
    if filters.region_id is not None:
        query = query.where(KOL.region_id == filters.region_id)

    if filters.tags:
        # KOL must have ALL requested tags (uses PostgreSQL array overlap)
        query = query.where(KOL.tags.overlap(filters.tags))

    if filters.min_score is not None:
        query = query.where(KOL.quality_score >= filters.min_score)
    if filters.max_score is not None:
        query = query.where(KOL.quality_score <= filters.max_score)

    if filters.keyword:
        pattern = f"%{filters.keyword}%"
        query = query.where(
            or_(
                KOL.name.ilike(pattern),
                KOL.notes.ilike(pattern),
                KOL.contact_person.ilike(pattern),
            )
        )

    # Follower / engagement filters require a join to KOLPlatform
    needs_platform_join = any(
        [
            filters.min_followers,
            filters.max_followers,
            filters.min_engagement,
            filters.max_engagement,
            filters.platform,
        ]
    )

    if needs_platform_join:
        query = query.join(KOLPlatform, KOL.id == KOLPlatform.kol_id)

        if filters.platform:
            # Map schema enum value to model enum
            try:
                plat = PlatformType(filters.platform.value)
                query = query.where(KOLPlatform.platform == plat)
            except ValueError:
                pass

        if filters.min_followers is not None:
            query = query.where(KOLPlatform.followers >= filters.min_followers)
        if filters.max_followers is not None:
            query = query.where(KOLPlatform.followers <= filters.max_followers)
        if filters.min_engagement is not None:
            query = query.where(KOLPlatform.engagement_rate >= filters.min_engagement)
        if filters.max_engagement is not None:
            query = query.where(KOLPlatform.engagement_rate <= filters.max_engagement)

        # Avoid duplicates when joining
        query = query.distinct()

    # Collaboration status / assigned BD filters require subquery on Collaboration
    if filters.collab_status or filters.assigned_bd:
        collab_filter = select(Collaboration.kol_id).where(Collaboration.deleted_at.is_(None))
        if filters.collab_status:
            from app.models.collaboration import CollaborationStatus

            try:
                target_status = CollaborationStatus(filters.collab_status)
                collab_filter = collab_filter.where(Collaboration.status == target_status)
            except ValueError:
                pass
        if filters.assigned_bd:
            # Support filtering by BD user ID or name
            from app.models.user import User as UserModel

            bd_pattern = f"%{filters.assigned_bd}%"
            bd_subq = select(UserModel.id).where(
                or_(
                    UserModel.full_name.ilike(bd_pattern),
                    UserModel.id.cast(sa.String).ilike(bd_pattern),
                )
            )
            collab_filter = collab_filter.where(Collaboration.assigned_bd.in_(bd_subq))
        query = query.where(KOL.id.in_(collab_filter.distinct()))

    query = query.order_by(KOL.created_at.desc())
    result = await paginate(db, query, page, page_size)
    await _attach_collab_status(db, result.items)
    return result


# ---------------------------------------------------------------------------
# CRUD
# ---------------------------------------------------------------------------


async def create_kol(db: AsyncSession, data: KOLCreate) -> KOL:
    from app.models.kol import KOLSource

    source = KOLSource.manual
    if data.source == "crawler":
        source = KOLSource.crawler

    kol = KOL(
        name=data.name,
        contact_person=data.contact_person,
        contact_info=data.contact_info,
        region_id=data.region_id,
        tags=data.tags,
        pricing=data.pricing,
        notes=data.notes,
        source=source,
    )
    db.add(kol)
    await db.flush()
    await db.refresh(kol)
    return kol


async def get_kol(db: AsyncSession, kol_id: uuid.UUID) -> KOL:
    result = await db.execute(select(KOL).where(KOL.id == kol_id, KOL.deleted_at.is_(None)))
    kol = result.scalar_one_or_none()
    if kol is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="KOL not found")
    await _attach_collab_status(db, [kol])
    return kol


_KOL_UPDATABLE_FIELDS = {
    "name",
    "contact_person",
    "contact_info",
    "region_id",
    "tags",
    "pricing",
    "notes",
    "created_at",
}


async def update_kol(db: AsyncSession, kol_id: uuid.UUID, data: KOLUpdate) -> KOL:
    kol = await get_kol(db, kol_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field in _KOL_UPDATABLE_FIELDS:
            setattr(kol, field, value)
    await db.flush()
    await db.refresh(kol)
    return kol


async def delete_kol(db: AsyncSession, kol_id: uuid.UUID) -> None:
    kol = await get_kol(db, kol_id)
    kol.deleted_at = datetime.utcnow()
    await db.flush()


# ---------------------------------------------------------------------------
# Platform management
# ---------------------------------------------------------------------------


async def add_platform(db: AsyncSession, kol_id: uuid.UUID, data: KOLPlatformCreate) -> KOLPlatform:
    # Ensure KOL exists
    await get_kol(db, kol_id)

    platform = KOLPlatform(
        kol_id=kol_id,
        platform=PlatformType(data.platform.value),
        handle=data.handle,
        url=str(data.url) if data.url else None,
        followers=data.followers,
        engagement_rate=data.engagement_rate,
    )
    db.add(platform)
    await db.flush()
    await db.refresh(platform)
    return platform


async def remove_platform(db: AsyncSession, kol_id: uuid.UUID, platform_id: uuid.UUID) -> None:
    result = await db.execute(
        select(KOLPlatform).where(
            KOLPlatform.id == platform_id,
            KOLPlatform.kol_id == kol_id,
        )
    )
    platform = result.scalar_one_or_none()
    if platform is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Platform not found for this KOL",
        )
    await db.delete(platform)
    await db.flush()


# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------


async def export_kols_csv(db: AsyncSession, current_user: User) -> str:
    """Return a CSV string of all KOLs visible to *current_user*."""
    query = select(KOL).where(KOL.deleted_at.is_(None))
    query = region_filter(query, KOL, current_user)
    query = query.order_by(KOL.created_at.desc())

    result = await db.execute(query)
    kols = result.scalars().all()

    def _sanitize_csv_cell(value: str) -> str:
        """Prevent CSV formula injection by prefixing dangerous characters."""
        if value and value[0] in ("=", "+", "-", "@", "\t", "\r"):
            return f"'{value}"
        return value

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "id",
            "name",
            "contact_person",
            "region_id",
            "quality_score",
            "tags",
            "source",
            "created_at",
        ]
    )
    for kol in kols:
        writer.writerow(
            [
                str(kol.id),
                _sanitize_csv_cell(kol.name),
                _sanitize_csv_cell(kol.contact_person or ""),
                str(kol.region_id) if kol.region_id else "",
                kol.quality_score or "",
                _sanitize_csv_cell(";".join(kol.tags) if kol.tags else ""),
                kol.source.value if kol.source else "",
                kol.created_at.isoformat() if kol.created_at else "",
            ]
        )

    return output.getvalue()
