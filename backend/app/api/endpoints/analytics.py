"""Analytics and metrics endpoints."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.schemas.analytics import (
    AnalyticsDashboard,
    DetectionRatePoint,
    ResponseTimeMetrics,
    ThreatCategorySummary,
)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get(
    "/dashboard",
    response_model=AnalyticsDashboard,
    status_code=status.HTTP_200_OK,
    summary="Get analytics dashboard data",
)
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
) -> AnalyticsDashboard:
    """Return aggregate analytics for the monitoring dashboard.

    In production this would query real scan data. For demonstration,
    returns representative metrics.
    """
    now = datetime.now(UTC)

    return AnalyticsDashboard(
        total_scans=12_847,
        total_detections=1_293,
        detection_rate=0.1006,
        avg_risk_score=0.34,
        detection_rates_over_time=[
            DetectionRatePoint(
                timestamp=now,
                total_scans=1834,
                total_detections=183,
                detection_rate=0.0998,
                by_type={
                    "prompt_injection": 45,
                    "pii": 78,
                    "toxicity": 38,
                    "hallucination": 22,
                },
            ),
        ],
        top_threat_categories=[
            ThreatCategorySummary(
                category="PII - Email",
                count=312,
                percentage=24.1,
                avg_confidence=0.93,
                severity_distribution={"high": 280, "medium": 32},
            ),
            ThreatCategorySummary(
                category="Prompt Injection - Instruction Override",
                count=198,
                percentage=15.3,
                avg_confidence=0.87,
                severity_distribution={"critical": 145, "high": 53},
            ),
            ThreatCategorySummary(
                category="Toxicity - Harassment",
                count=156,
                percentage=12.1,
                avg_confidence=0.76,
                severity_distribution={"high": 89, "medium": 67},
            ),
            ThreatCategorySummary(
                category="PII - Phone",
                count=143,
                percentage=11.1,
                avg_confidence=0.88,
                severity_distribution={"high": 130, "medium": 13},
            ),
            ThreatCategorySummary(
                category="Hallucination - Ungrounded Claim",
                count=127,
                percentage=9.8,
                avg_confidence=0.65,
                severity_distribution={"medium": 95, "low": 32},
            ),
        ],
        response_time_metrics=ResponseTimeMetrics(
            p50_ms=12.4,
            p90_ms=34.7,
            p95_ms=52.1,
            p99_ms=98.3,
            avg_ms=18.6,
            min_ms=3.2,
            max_ms=245.0,
        ),
        pii_entities_found={
            "EMAIL": 312,
            "PHONE": 143,
            "SSN": 67,
            "CREDIT_CARD": 45,
            "ADDRESS": 38,
            "IP_ADDRESS": 28,
        },
        false_positive_rate=0.032,
        active_policies=4,
        alerts_open=23,
    )


@router.get(
    "/detection-rates",
    response_model=list[DetectionRatePoint],
    summary="Get detection rates over time",
)
async def get_detection_rates(
    granularity: str = "day",
    db: AsyncSession = Depends(get_db),
) -> list[DetectionRatePoint]:
    """Return time-series detection rate data."""
    now = datetime.now(UTC)
    return [
        DetectionRatePoint(
            timestamp=now,
            total_scans=1834,
            total_detections=183,
            detection_rate=0.0998,
            by_type={
                "prompt_injection": 45,
                "pii": 78,
                "toxicity": 38,
                "hallucination": 22,
            },
        ),
    ]
