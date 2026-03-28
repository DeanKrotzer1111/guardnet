"""Tests for the /api/analytics endpoint."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


class TestAnalyticsEndpoint:
    """Test analytics API."""

    @pytest.mark.asyncio
    async def test_get_dashboard(self, client: AsyncClient) -> None:
        response = await client.get("/api/analytics/dashboard")
        assert response.status_code == 200
        data = response.json()
        assert data["total_scans"] > 0
        assert data["detection_rate"] >= 0
        assert "response_time_metrics" in data
        assert "top_threat_categories" in data

    @pytest.mark.asyncio
    async def test_get_detection_rates(self, client: AsyncClient) -> None:
        response = await client.get("/api/analytics/detection-rates")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
