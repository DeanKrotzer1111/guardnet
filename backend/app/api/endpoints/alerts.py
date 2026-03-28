"""Alert management endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.schemas.alert import AlertResponse, AlertStats, AlertUpdate
from backend.app.services.alert_service import AlertService

router = APIRouter(prefix="/alerts", tags=["Alerts"])

DEMO_ORG_ID = "demo-org-001"


@router.get("", response_model=list[AlertResponse], summary="List alerts")
async def list_alerts(
    status_filter: str | None = None,
    severity: str | None = None,
    detection_type: str | None = None,
    page: int = 1,
    per_page: int = 20,
    db: AsyncSession = Depends(get_db),
) -> list[AlertResponse]:
    """List alerts with optional filtering."""
    service = AlertService(db)
    alerts, _total = await service.list_alerts(
        organization_id=DEMO_ORG_ID,
        status=status_filter,
        severity=severity,
        detection_type=detection_type,
        page=page,
        per_page=per_page,
    )
    return [AlertResponse.model_validate(a) for a in alerts]


@router.get("/stats", response_model=AlertStats, summary="Get alert statistics")
async def get_alert_stats(
    db: AsyncSession = Depends(get_db),
) -> AlertStats:
    """Get aggregated alert statistics for the dashboard."""
    service = AlertService(db)
    return await service.get_stats(DEMO_ORG_ID)


@router.get("/{alert_id}", response_model=AlertResponse, summary="Get alert by ID")
async def get_alert(
    alert_id: str,
    db: AsyncSession = Depends(get_db),
) -> AlertResponse:
    """Retrieve a single alert."""
    service = AlertService(db)
    alert = await service.get_by_id(alert_id)
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return AlertResponse.model_validate(alert)


@router.patch("/{alert_id}", response_model=AlertResponse, summary="Update alert status")
async def update_alert(
    alert_id: str,
    data: AlertUpdate,
    db: AsyncSession = Depends(get_db),
) -> AlertResponse:
    """Update an alert's status (acknowledge, dismiss, escalate, resolve)."""
    service = AlertService(db)
    alert = await service.update_status(alert_id, data)
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return AlertResponse.model_validate(alert)
