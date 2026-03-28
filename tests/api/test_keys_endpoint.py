"""Tests for the /api/keys endpoint."""

from __future__ import annotations

import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.organization import Organization


async def _create_demo_org(db: AsyncSession) -> None:
    """Ensure the demo org exists for key creation."""
    from datetime import UTC, datetime

    org = Organization(
        id="demo-org-001",
        name="Demo Org",
        slug="demo-org",
        contact_email="demo@guardnet.dev",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    db.add(org)
    await db.flush()


class TestKeysEndpoint:
    """Test API key management."""

    @pytest.mark.asyncio
    async def test_create_api_key(self, client: AsyncClient, db_session: AsyncSession) -> None:
        await _create_demo_org(db_session)
        response = await client.post(
            "/api/keys",
            json={"name": "Test Key", "rate_limit": 50},
        )
        assert response.status_code == 201
        data = response.json()
        assert "key" in data
        assert data["key"].startswith("gn_")
        assert data["name"] == "Test Key"

    @pytest.mark.asyncio
    async def test_list_api_keys(self, client: AsyncClient, db_session: AsyncSession) -> None:
        await _create_demo_org(db_session)
        await client.post("/api/keys", json={"name": "Key 1"})
        response = await client.get("/api/keys")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_revoke_api_key(self, client: AsyncClient, db_session: AsyncSession) -> None:
        await _create_demo_org(db_session)
        create_resp = await client.post("/api/keys", json={"name": "Revoke Test"})
        key_id = create_resp.json()["id"]
        response = await client.delete(f"/api/keys/{key_id}")
        assert response.status_code == 204
