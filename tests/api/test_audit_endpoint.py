"""Tests for the /api/audit endpoint."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


class TestAuditEndpoint:
    """Test audit log API."""

    @pytest.mark.asyncio
    async def test_list_audit_logs_empty(self, client: AsyncClient) -> None:
        response = await client.get("/api/audit")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []
        assert data["page"] == 1
