"""Tests for the /api/policies endpoint."""

from __future__ import annotations

import pytest
from httpx import AsyncClient

from backend.app.services.policy_service import DEFAULT_POLICY_YAML


class TestPoliciesEndpoint:
    """Test policy CRUD API."""

    @pytest.mark.asyncio
    async def test_create_policy(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/policies",
            json={
                "name": "Test Policy",
                "description": "A test policy",
                "rules_yaml": DEFAULT_POLICY_YAML,
                "action": "flag",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Policy"
        assert data["is_active"] is True

    @pytest.mark.asyncio
    async def test_list_policies(self, client: AsyncClient) -> None:
        # Create one first
        await client.post(
            "/api/policies",
            json={
                "name": "List Test",
                "rules_yaml": DEFAULT_POLICY_YAML,
            },
        )
        response = await client.get("/api/policies")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_policy_by_id(self, client: AsyncClient) -> None:
        create_resp = await client.post(
            "/api/policies",
            json={
                "name": "Get Test",
                "rules_yaml": DEFAULT_POLICY_YAML,
            },
        )
        policy_id = create_resp.json()["id"]
        response = await client.get(f"/api/policies/{policy_id}")
        assert response.status_code == 200
        assert response.json()["id"] == policy_id

    @pytest.mark.asyncio
    async def test_get_nonexistent_policy(self, client: AsyncClient) -> None:
        response = await client.get("/api/policies/nonexistent-id")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_policy(self, client: AsyncClient) -> None:
        create_resp = await client.post(
            "/api/policies",
            json={
                "name": "Update Test",
                "rules_yaml": DEFAULT_POLICY_YAML,
            },
        )
        policy_id = create_resp.json()["id"]
        response = await client.put(
            f"/api/policies/{policy_id}",
            json={"name": "Updated Name"},
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Name"

    @pytest.mark.asyncio
    async def test_delete_policy(self, client: AsyncClient) -> None:
        create_resp = await client.post(
            "/api/policies",
            json={
                "name": "Delete Test",
                "rules_yaml": DEFAULT_POLICY_YAML,
            },
        )
        policy_id = create_resp.json()["id"]
        response = await client.delete(f"/api/policies/{policy_id}")
        assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_validate_policy_yaml(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/policies/validate",
            json={
                "name": "Validate",
                "rules_yaml": DEFAULT_POLICY_YAML,
            },
        )
        assert response.status_code == 200
        assert response.json()["valid"] is True

    @pytest.mark.asyncio
    async def test_invalid_yaml_rejected(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/policies",
            json={
                "name": "Bad YAML",
                "rules_yaml": "not_a_valid: policy",
            },
        )
        assert response.status_code == 422
