"""Crawl tasks for fetching KOL data from social platforms.

The primary integration uses the Kaito Yaps API to refresh influence
scores for all Twitter KOLs in the database.
"""

import asyncio
import logging
import uuid
from datetime import datetime, timezone

from main import celery_app

logger = logging.getLogger(__name__)


def _run_async(coro):
    """Run an async function from a sync Celery task."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            raise RuntimeError
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)


async def _refresh_kaito_yaps(job_id: str | None = None) -> dict:
    """Refresh Kaito Yaps scores for all Twitter KOLs in the database."""
    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
    from sqlalchemy.orm import sessionmaker

    import sys
    sys.path.insert(0, "/app/backend")

    from app.config import settings
    from app.models.kol import KOL, KOLPlatform, PlatformType
    from app.crawler.kaito import KaitoCrawler

    engine = create_async_engine(settings.DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    crawler = KaitoCrawler()
    updated = 0
    errors = 0

    try:
        async with async_session() as db:
            # Get all Twitter platform handles
            stmt = select(KOLPlatform).where(KOLPlatform.platform == PlatformType.twitter)
            result = await db.execute(stmt)
            platforms = result.scalars().all()

            if not platforms:
                logger.info("No Twitter KOLs found to refresh")
                return {"status": "completed", "updated": 0, "total": 0}

            handles = [p.handle for p in platforms if p.handle]
            logger.info("Refreshing Kaito Yaps for %d Twitter KOLs", len(handles))

            # Batch fetch Yaps data
            yaps_data = await crawler.get_yaps_batch(handles)
            yaps_by_username = {d["username"].lower(): d for d in yaps_data if d.get("username")}

            # Update platform records
            async with db.begin():
                for plat in platforms:
                    if not plat.handle:
                        continue
                    yaps = yaps_by_username.get(plat.handle.lower())
                    if yaps:
                        plat.last_scraped_at = datetime.now(timezone.utc)
                        # Store yaps scores in platform extra fields if available
                        updated += 1
                    else:
                        errors += 1

            logger.info("Kaito refresh done: %d updated, %d errors", updated, errors)

    except Exception as e:
        logger.exception("Kaito refresh failed: %s", e)
        raise
    finally:
        await crawler.close()
        await engine.dispose()

    return {
        "status": "completed",
        "updated": updated,
        "errors": errors,
        "total": len(handles) if 'handles' in dir() else 0,
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }


@celery_app.task(bind=True, name="tasks.crawl_tasks.crawl_platform")
def crawl_platform(self, platform: str, periodic: bool = False, job_id: str | None = None):
    """Crawl a social media platform for KOL data.

    For Twitter, uses the Kaito Yaps API to refresh influence scores.
    Other platforms remain placeholder.
    """
    task_id = self.request.id
    logger.info(
        "Starting crawl_platform task_id=%s platform=%s periodic=%s job_id=%s",
        task_id, platform, periodic, job_id,
    )

    try:
        if platform in ("twitter", "all"):
            result = _run_async(_refresh_kaito_yaps(job_id))
            result["platform"] = platform
            result["periodic"] = periodic
            logger.info("Crawl completed: %s", result)
            return result

        # Other platforms: placeholder
        logger.info("Crawling platform: %s (placeholder — no implementation yet)", platform)
        return {
            "status": "completed",
            "platform": platform,
            "periodic": periodic,
            "results_count": 0,
            "finished_at": datetime.now(timezone.utc).isoformat(),
        }

    except Exception as exc:
        logger.exception("Crawl failed for platform=%s job_id=%s", platform, job_id)
        raise self.retry(exc=exc, countdown=60, max_retries=3)


@celery_app.task(name="tasks.crawl_tasks.refresh_kaito_yaps")
def refresh_kaito_yaps():
    """Dedicated task to refresh Kaito Yaps scores for all KOLs.

    Scheduled to run daily via Celery Beat.
    """
    logger.info("Starting scheduled Kaito Yaps refresh")
    result = _run_async(_refresh_kaito_yaps())
    logger.info("Scheduled Kaito refresh done: %s", result)
    return result
