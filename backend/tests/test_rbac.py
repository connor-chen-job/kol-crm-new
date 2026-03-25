"""Tests for role-based access control across endpoints."""

import pytest
from httpx import AsyncClient

from app.models.user import User
from tests.conftest import auth_header


class TestCrawlerAdminOnly:
    """Crawler endpoints should only be accessible by admin."""

    async def test_admin_can_list_jobs(self, client: AsyncClient, admin_user: User):
        resp = await client.get(
            "/api/v1/crawler/jobs", headers=auth_header(admin_user)
        )
        assert resp.status_code == 200

    async def test_bd_cannot_list_jobs(self, client: AsyncClient, bd_user: User):
        resp = await client.get(
            "/api/v1/crawler/jobs", headers=auth_header(bd_user)
        )
        assert resp.status_code == 403

    async def test_parttime_cannot_list_jobs(
        self, client: AsyncClient, parttime_user: User
    ):
        resp = await client.get(
            "/api/v1/crawler/jobs", headers=auth_header(parttime_user)
        )
        assert resp.status_code == 403

    async def test_unauthenticated_cannot_list_jobs(self, client: AsyncClient):
        resp = await client.get("/api/v1/crawler/jobs")
        assert resp.status_code == 401


class TestReportsManagerOnly:
    """Reports endpoints should only be accessible by admin and regional_manager."""

    async def test_admin_can_view_dashboard(
        self, client: AsyncClient, admin_user: User
    ):
        resp = await client.get(
            "/api/v1/reports/dashboard", headers=auth_header(admin_user)
        )
        assert resp.status_code == 200

    async def test_bd_cannot_view_dashboard(self, client: AsyncClient, bd_user: User):
        resp = await client.get(
            "/api/v1/reports/dashboard", headers=auth_header(bd_user)
        )
        assert resp.status_code == 403

    async def test_parttime_cannot_view_dashboard(
        self, client: AsyncClient, parttime_user: User
    ):
        resp = await client.get(
            "/api/v1/reports/dashboard", headers=auth_header(parttime_user)
        )
        assert resp.status_code == 403


class TestKOLPermissions:
    """KOL write operations require appropriate roles."""

    async def test_parttime_cannot_create_kol(
        self, client: AsyncClient, parttime_user: User
    ):
        resp = await client.post(
            "/api/v1/kols/",
            json={"name": "Test KOL"},
            headers=auth_header(parttime_user),
        )
        assert resp.status_code == 403

    async def test_bd_can_create_kol(
        self, client: AsyncClient, bd_user: User, test_region
    ):
        resp = await client.post(
            "/api/v1/kols/",
            json={"name": "Test KOL from BD", "contact_person": "Tester", "region_id": str(test_region.id)},
            headers=auth_header(bd_user),
        )
        assert resp.status_code == 201
