"""Tests for the /api/alerts endpoint."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


class TestAlertsEndpoint:
    """Test alert management API."""

    @pytest.mark.asyncio
    async def test_list_alerts_empty(self, client: AsyncClient) -> None:
        response = await client.get("/api/alerts")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_nonexistent_alert(self, client: AsyncClient) -> None:
        response = await client.get("/api/alerts/nonexistent-id")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_alert_stats(self, client: AsyncClient) -> None:
        response = await client.get("/api/alerts/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "by_status" in data
        assert "by_severity" in data
