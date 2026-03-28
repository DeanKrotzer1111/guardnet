"""Schemas for analytics and metrics endpoints."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class AnalyticsQuery(BaseModel):
    """Query parameters for analytics endpoints."""

    start_date: datetime | None = None
    end_date: datetime | None = None
    granularity: str = Field("day", pattern=r"^(hour|day|week|month)$")
    detection_types: list[str] | None = None


class DetectionRatePoint(BaseModel):
    """Single data point for detection rate timeseries."""

    timestamp: datetime
    total_scans: int
    total_detections: int
    detection_rate: float
    by_type: dict[str, int]


class ThreatCategorySummary(BaseModel):
    """Summary of detections for a single threat category."""

    category: str
    count: int
    percentage: float
    avg_confidence: float
    severity_distribution: dict[str, int]


class ResponseTimeMetrics(BaseModel):
    """Response time percentile metrics."""

    p50_ms: float
    p90_ms: float
    p95_ms: float
    p99_ms: float
    avg_ms: float
    min_ms: float
    max_ms: float


class AnalyticsDashboard(BaseModel):
    """Aggregate analytics for the dashboard."""

    total_scans: int
    total_detections: int
    detection_rate: float
    avg_risk_score: float
    detection_rates_over_time: list[DetectionRatePoint]
    top_threat_categories: list[ThreatCategorySummary]
    response_time_metrics: ResponseTimeMetrics
    pii_entities_found: dict[str, int]
    false_positive_rate: float
    active_policies: int
    alerts_open: int


class AuditLogEntry(BaseModel):
    """Single audit log entry."""

    id: str
    organization_id: str | None
    actor: str
    action: str
    resource_type: str
    resource_id: str | None
    details: dict[str, Any] | None
    ip_address: str | None
    user_agent: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AuditLogListResponse(BaseModel):
    """Paginated audit log response."""

    items: list[AuditLogEntry]
    total: int
    page: int
    per_page: int
    pages: int
