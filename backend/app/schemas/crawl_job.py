from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CrawlJobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------


class CrawlJobCreate(BaseModel):
    platform: str = Field(..., min_length=1, max_length=50)
    query_params: dict = Field(default_factory=dict)


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class CrawlJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    platform: str
    query_params: dict
    status: CrawlJobStatus
    results_count: int = 0
    error_message: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime
    updated_at: datetime | None = None


class CrawlJobList(BaseModel):
    """Paginated list of crawl jobs."""

    model_config = ConfigDict(from_attributes=True)

    items: list[CrawlJobResponse]
    total: int
    page: int
    page_size: int
