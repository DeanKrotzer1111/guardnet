"""Schemas for alert management."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class AlertResponse(BaseModel):
    """Alert response model."""

    id: str
    organization_id: str
    detection_type: str
    severity: str
    status: str
    confidence_score: float
    title: str
    description: str | None
    source_content: str | None
    matched_patterns: str | None
    metadata_json: str | None
    api_key_id: str | None
    resolved_by: str | None
    resolved_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AlertUpdate(BaseModel):
    """Request to update an alert's status."""

    status: str = Field(..., pattern=r"^(acknowledged|dismissed|escalated|resolved)$")
    resolved_by: str | None = None
    notes: str | None = None


class AlertListParams(BaseModel):
    """Query parameters for listing alerts."""

    status: str | None = None
    severity: str | None = None
    detection_type: str | None = None
    page: int = Field(1, ge=1)
    per_page: int = Field(20, ge=1, le=100)
    sort_by: str = "created_at"
    sort_order: str = Field("desc", pattern=r"^(asc|desc)$")


class AlertStats(BaseModel):
    """Aggregated alert statistics."""

    total: int
    by_status: dict[str, int]
    by_severity: dict[str, int]
    by_detection_type: dict[str, int]
    recent_24h: int
    trend: dict[str, Any]  # Daily counts for the past 7 days
