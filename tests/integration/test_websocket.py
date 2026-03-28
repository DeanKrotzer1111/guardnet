"""Tests for WebSocket connection manager."""

from __future__ import annotations

import pytest

from backend.app.api.endpoints.websocket import ConnectionManager


class TestConnectionManager:
    """Test WebSocket connection manager logic."""

    def test_initial_state(self) -> None:
        manager = ConnectionManager()
        assert manager.connection_count == 0
        assert manager.active_connections == []

    def test_connection_count_property(self) -> None:
        manager = ConnectionManager()
        assert manager.connection_count == 0
