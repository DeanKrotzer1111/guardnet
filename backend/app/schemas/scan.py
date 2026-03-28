"""Schemas for content scanning endpoints."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ScanRequest(BaseModel):
    """Request payload for the /api/scan endpoint."""

    content: str = Field(..., min_length=1, max_length=100_000, description="Text content to scan")
    context: str | None = Field(
        None,
        max_length=100_000,
        description="Reference context for hallucination grounding",
    )
    detectors: list[str] | None = Field(
        None,
        description="Specific detectors to run. Defaults to all. "
        "Options: prompt_injection, pii, toxicity, hallucination",
    )
    redact_pii: bool = Field(
        False, description="Whether to return redacted content"
    )
    policy_id: str | None = Field(
        None, description="Policy to evaluate against"
    )
    metadata: dict[str, Any] | None = Field(
        None, description="Arbitrary metadata to attach to the scan"
    )


class DetectionDetail(BaseModel):
    """Individual detection finding."""

    detected: bool
    detection_type: str
    confidence: float
    severity: str
    category: str
    description: str
    matched_text: str | None = None
    start_position: int | None = None
    end_position: int | None = None
    suggestion: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ScanResponse(BaseModel):
    """Response from the /api/scan endpoint."""

    scan_id: str
    timestamp: datetime
    is_safe: bool
    risk_score: float = Field(..., ge=0.0, le=1.0, description="Aggregate risk score")
    detections: list[DetectionDetail]
    detection_summary: dict[str, int]  # e.g. {"prompt_injection": 2, "pii": 3}
    redacted_content: str | None = None
    redactions: list[dict[str, Any]] | None = None
    processing_time_ms: float
    policy_action: str | None = None  # flag, block, redact, alert


class ScanStreamChunk(BaseModel):
    """Streaming chunk for real-time scan results."""

    scan_id: str
    detection_type: str
    result: DetectionDetail
    is_final: bool = False
