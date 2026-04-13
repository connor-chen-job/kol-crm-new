"""Main API router — includes all sub-routers with appropriate prefixes and tags."""

from fastapi import APIRouter

from app.api.affiliates import router as affiliates_router
from app.api.audit import router as audit_router
from app.api.auth import router as auth_router
from app.api.campaigns import router as campaigns_router
from app.api.collaborations import router as collaborations_router
from app.api.crawler import router as crawler_router
from app.api.dashboard import router as dashboard_router
from app.api.kols import router as kols_router
from app.api.regions import router as regions_router
from app.api.reports import router as reports_router
from app.api.users import router as users_router

router = APIRouter()

router.include_router(users_router, prefix="/admin/users", tags=["admin"])
router.include_router(auth_router, prefix="/auth", tags=["auth"])
router.include_router(users_router, prefix="/users", tags=["users"])
router.include_router(kols_router, prefix="/kols", tags=["kols"])
router.include_router(campaigns_router, prefix="/campaigns", tags=["campaigns"])
router.include_router(collaborations_router, prefix="/collaborations", tags=["collaborations"])
router.include_router(affiliates_router, prefix="/affiliates", tags=["affiliates"])
router.include_router(crawler_router, prefix="/crawler", tags=["crawler"])
router.include_router(dashboard_router, prefix="/dashboard", tags=["dashboard"])
router.include_router(regions_router, prefix="/regions", tags=["regions"])
router.include_router(reports_router, prefix="/reports", tags=["reports"])
router.include_router(audit_router, prefix="/audit-logs", tags=["audit"])
