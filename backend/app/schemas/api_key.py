"""Schemas for API key management."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class ApiKeyCreate(BaseModel):
    """Request to create a new API key."""

    name: str = Field(..., min_length=1, max_length=255)
    scopes: list[str] | None = Field(
        None, description="Permission scopes: scan, policies, alerts, analytics, admin"
    )
    rate_limit: int = Field(100, ge=1, le=10_000, description="Requests per minute")
    expires_in_days: int | None = Field(
        None, ge=1, le=365, description="Key expiration in days from now"
    )


class ApiKeyResponse(BaseModel):
    """API key response (returned on creation, includes the full key)."""

    id: str
    name: str
    key: str  # Only returned on creation
    key_prefix: str
    scopes: list[str] | None
    rate_limit: int
    is_active: bool
    expires_at: datetime | None
    created_at: datetime


class ApiKeyListItem(BaseModel):
    """API key in a list (does not expose the full key)."""

    id: str
    name: str
    key_prefix: str
    scopes: list[str] | None
    rate_limit: int
    is_active: bool
    last_used_at: datetime | None
    expires_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ApiKeyUpdate(BaseModel):
    """Request to update an API key."""

    name: str | None = Field(None, min_length=1, max_length=255)
    scopes: list[str] | None = None
    rate_limit: int | None = Field(None, ge=1, le=10_000)
    is_active: bool | None = None
