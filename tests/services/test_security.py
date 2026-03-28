"""Tests for security utilities."""

from __future__ import annotations

import pytest

from backend.app.core.security import (
    create_access_token,
    generate_api_key,
    hash_api_key,
    hash_password,
    verify_access_token,
    verify_password,
)


class TestSecurity:
    """Test security utility functions."""

    def test_generate_api_key_prefix(self) -> None:
        key = generate_api_key()
        assert key.startswith("gn_")
        assert len(key) > 10

    def test_generate_api_key_custom_prefix(self) -> None:
        key = generate_api_key(prefix="test")
        assert key.startswith("test_")

    def test_hash_api_key_deterministic(self) -> None:
        key = "gn_test_key_123"
        h1 = hash_api_key(key)
        h2 = hash_api_key(key)
        assert h1 == h2
        assert len(h1) == 64  # SHA-256 hex

    def test_hash_api_key_different_keys(self) -> None:
        h1 = hash_api_key("key_a")
        h2 = hash_api_key("key_b")
        assert h1 != h2

    def test_access_token_roundtrip(self) -> None:
        data = {"sub": "user-123", "org": "org-456"}
        token = create_access_token(data)
        payload = verify_access_token(token)
        assert payload is not None
        assert payload["sub"] == "user-123"
        assert payload["org"] == "org-456"

    def test_invalid_token(self) -> None:
        result = verify_access_token("invalid.token.here")
        assert result is None

    def test_password_hashing(self) -> None:
        password = "securePassword123!"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True
        assert verify_password("wrong", hashed) is False
