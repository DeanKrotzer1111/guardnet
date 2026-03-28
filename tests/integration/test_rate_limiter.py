"""Tests for rate limiting middleware."""

from __future__ import annotations

import pytest

from backend.app.api.middleware.rate_limiter import RateLimitState


class TestRateLimiter:
    """Test the in-memory rate limiter."""

    def test_allows_under_limit(self) -> None:
        state = RateLimitState()
        for _ in range(5):
            assert state.is_allowed("test-key", max_requests=10, window_seconds=60) is True

    def test_blocks_over_limit(self) -> None:
        state = RateLimitState()
        for _ in range(10):
            state.is_allowed("test-key", max_requests=10, window_seconds=60)
        assert state.is_allowed("test-key", max_requests=10, window_seconds=60) is False

    def test_different_keys_independent(self) -> None:
        state = RateLimitState()
        for _ in range(10):
            state.is_allowed("key-a", max_requests=10, window_seconds=60)
        # key-a is at limit
        assert state.is_allowed("key-a", max_requests=10, window_seconds=60) is False
        # key-b should still be fine
        assert state.is_allowed("key-b", max_requests=10, window_seconds=60) is True

    def test_remaining_count(self) -> None:
        state = RateLimitState()
        for _ in range(3):
            state.is_allowed("test", max_requests=10, window_seconds=60)
        remaining = state.remaining("test", max_requests=10, window_seconds=60)
        assert remaining == 7
