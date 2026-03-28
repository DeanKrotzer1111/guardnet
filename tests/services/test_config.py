"""Tests for application configuration."""

from __future__ import annotations

import pytest

from backend.app.core.config import Settings


class TestSettings:
    """Test configuration parsing and defaults."""

    def test_default_values(self) -> None:
        settings = Settings(database_url="sqlite+aiosqlite:///./test.db")
        assert settings.app_name == "GuardNet"
        assert settings.app_env == "development"
        assert settings.debug is True
        assert settings.port == 8000

    def test_threshold_bounds(self) -> None:
        settings = Settings(
            prompt_injection_threshold=0.5,
            toxicity_threshold=0.3,
            hallucination_threshold=0.1,
        )
        assert settings.prompt_injection_threshold == 0.5
        assert settings.toxicity_threshold == 0.3

    def test_is_production(self) -> None:
        dev = Settings(app_env="development")
        assert dev.is_production is False
        prod = Settings(app_env="production")
        assert prod.is_production is True

    def test_cors_origins_string(self) -> None:
        settings = Settings(cors_origins="http://a.com,http://b.com")
        assert settings.cors_origins == ["http://a.com", "http://b.com"]

    def test_cors_origins_list(self) -> None:
        settings = Settings(cors_origins=["http://a.com"])
        assert settings.cors_origins == ["http://a.com"]
