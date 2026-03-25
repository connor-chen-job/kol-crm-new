"""Celery application entry point for the KOL CRM worker."""

import os

from celery import Celery
from celery.schedules import crontab

# Redis broker URL from environment
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery_app = Celery(
    "kol_crm_worker",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

# Explicitly import task modules so Celery registers them
import tasks.crawl_tasks  # noqa: F401, E402
import tasks.metrics_tasks  # noqa: F401, E402
import tasks.ai_scoring_tasks  # noqa: F401, E402

# Beat schedule for periodic tasks
celery_app.conf.beat_schedule = {
    "refresh-kol-platform-data-daily": {
        "task": "tasks.crawl_tasks.crawl_platform",
        "schedule": crontab(hour=2, minute=0),  # Every day at 02:00 UTC
        "args": ("all",),
        "kwargs": {"periodic": True},
    },
    "refresh-link-metrics-every-6h": {
        "task": "tasks.metrics_tasks.refresh_link_metrics",
        "schedule": crontab(hour="*/6", minute=15),  # Every 6 hours at :15
    },
}
