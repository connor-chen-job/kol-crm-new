"""Tests for authentication endpoints."""

import pytest
from httpx import AsyncClient

from app.models.user import User
from tests.conftest import TEST_PASSWORD, auth_header


class TestLogin:
    async def test_login_success(self, client: AsyncClient, admin_user: User):
        resp = await client.post(
            "/api/v1/auth/login",
            data={"username": admin_user.email, "password": TEST_PASSWORD},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert "access_token" in body
        assert "refresh_token" in body
        assert body["token_type"] == "bearer"

    async def test_login_wrong_password(self, client: AsyncClient, admin_user: User):
        resp = await client.post(
            "/api/v1/auth/login",
            data={"username": admin_user.email, "password": "wrongpassword"},
        )
        assert resp.status_code == 401

    async def test_login_nonexistent_user(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/auth/login",
            data={"username": "nobody@example.com", "password": "whatever"},
        )
        assert resp.status_code == 401


class TestMe:
    async def test_me_authenticated(self, client: AsyncClient, admin_user: User):
        resp = await client.get("/api/v1/auth/me", headers=auth_header(admin_user))
        assert resp.status_code == 200
        body = resp.json()
        assert body["email"] == admin_user.email
        assert body["role"] == "admin"

    async def test_me_no_token(self, client: AsyncClient):
        resp = await client.get("/api/v1/auth/me")
        assert resp.status_code == 401


class TestRefresh:
    async def test_refresh_success(self, client: AsyncClient, admin_user: User):
        # Login first
        login_resp = await client.post(
            "/api/v1/auth/login",
            data={"username": admin_user.email, "password": TEST_PASSWORD},
        )
        refresh_token = login_resp.json()["refresh_token"]

        # Refresh
        resp = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token},
        )
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    async def test_refresh_invalid_token(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": "invalid.token.here"},
        )
        assert resp.status_code == 401

    async def test_refresh_token_cannot_be_used_as_access(
        self, client: AsyncClient, admin_user: User
    ):
        login_resp = await client.post(
            "/api/v1/auth/login",
            data={"username": admin_user.email, "password": TEST_PASSWORD},
        )
        refresh_token = login_resp.json()["refresh_token"]

        # Try using refresh token as access token
        resp = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {refresh_token}"},
        )
        assert resp.status_code == 401
