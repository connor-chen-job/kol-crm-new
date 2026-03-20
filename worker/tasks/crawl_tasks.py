"""Crawl tasks for fetching KOL data from social platforms."""

import logging
from datetime import datetime, timezone

from main import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="tasks.crawl_tasks.crawl_platform")
def crawl_platform(self, platform: str, periodic: bool = False, job_id: str | None = None):
    """Crawl a social media platform for KOL data.

    Args:
        platform: Platform name (twitter, instagram, youtube, telegram, tiktok, or 'all').
        periodic: Whether this is a periodic refresh (True) or manual trigger (False).
        job_id: Optional CrawlJob UUID to update status in DB.
    """
    task_id = self.request.id
    logger.info(
        "Starting crawl_platform task_id=%s platform=%s periodic=%s job_id=%s",
        task_id,
        platform,
        periodic,
        job_id,
    )

    # --- Placeholder implementation ---
    # In production, this would:
    # 1. Update CrawlJob status to 'running' in the database
    # 2. Instantiate the appropriate platform crawler
    # 3. Fetch KOL profiles and metrics
    # 4. Upsert results into the kols / kol_platforms tables
    # 5. Update CrawlJob status to 'completed' with results_count

    try:
        platforms = ["twitter", "instagram", "youtube", "telegram", "tiktok"] if platform == "all" else [platform]

        for plat in platforms:
            logger.info("Crawling platform: %s (placeholder - no actual crawling)", plat)
            # TODO: call actual crawler implementation
            # from backend.app.crawler.twitter import TwitterCrawler
            # crawler = TwitterCrawler()
            # results = crawler.search_kols(query_params)

        result = {
            "status": "completed",
            "platform": platform,
            "periodic": periodic,
            "results_count": 0,
            "finished_at": datetime.now(timezone.utc).isoformat(),
        }

        logger.info("Crawl completed: %s", result)
        return result

    except Exception as exc:
        logger.exception("Crawl failed for platform=%s job_id=%s", platform, job_id)
        # In production: update CrawlJob status to 'failed' with error_message
        raise self.retry(exc=exc, countdown=60, max_retries=3)
