"""Tests for health check and root endpoints."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


class TestHealthEndpoints:
    """Test infrastructure endpoints."""

    @pytest.mark.asyncio
    async def test_health_check(self, client: AsyncClient) -> None:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "guardnet"

    @pytest.mark.asyncio
    async def test_root(self, client: AsyncClient) -> None:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "GuardNet"
        assert "docs" in data

    @pytest.mark.asyncio
    async def test_timing_header(self, client: AsyncClient) -> None:
        response = await client.get("/health")
        assert "x-process-time-ms" in response.headers
