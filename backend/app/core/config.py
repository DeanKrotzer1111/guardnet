"""Application configuration using pydantic-settings."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from environment variables and .env files."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "GuardNet"
    app_env: Literal["development", "staging", "production"] = "development"
    debug: bool = True
    secret_key: str = "change-me-to-a-random-secret-key-in-production"
    api_version: str = "v1"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4

    # Database
    database_url: str = "sqlite+aiosqlite:///./guardnet.db"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Rate Limiting
    rate_limit_requests: int = 100
    rate_limit_window: int = 60  # seconds

    # Detection Thresholds
    prompt_injection_threshold: float = Field(default=0.7, ge=0.0, le=1.0)
    toxicity_threshold: float = Field(default=0.6, ge=0.0, le=1.0)
    hallucination_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    pii_confidence_threshold: float = Field(default=0.8, ge=0.0, le=1.0)

    # ML Models
    use_ml_models: bool = False
    model_cache_dir: str = "./model_cache"

    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | list[str]) -> list[str]:
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    # Logging
    log_level: str = "INFO"
    log_format: Literal["json", "console"] = "json"

    # Metrics
    enable_metrics: bool = True
    metrics_port: int = 9090

    # Admin
    admin_email: str = "admin@guardnet.dev"
    admin_api_key: str = "gn_dev_admin_key_change_me"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
