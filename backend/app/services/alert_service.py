"""Alert management service."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.detection.base import DetectionResult
from backend.app.models.alert import Alert
from backend.app.schemas.alert import AlertStats, AlertUpdate


class AlertService:
    """Manages alert lifecycle: creation, querying, and status updates."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_from_detection(
        self,
        result: DetectionResult,
        organization_id: str,
        api_key_id: str | None = None,
    ) -> Alert:
        """Create a new alert from a detection result."""
        alert = Alert(
            id=str(uuid.uuid4()),
            organization_id=organization_id,
            detection_type=result.detection_type.value,
            severity=result.severity.value,
            status="open",
            confidence_score=result.confidence,
            title=f"{result.detection_type.value}: {result.category}",
            description=result.description,
            source_content=result.matched_text,
            matched_patterns=json.dumps(result.metadata) if result.metadata else None,
            api_key_id=api_key_id,
        )
        self.session.add(alert)
        await self.session.flush()
        return alert

    async def get_by_id(self, alert_id: str) -> Alert | None:
        """Retrieve an alert by ID."""
        result = await self.session.execute(select(Alert).where(Alert.id == alert_id))
        return result.scalar_one_or_none()

    async def list_alerts(
        self,
        organization_id: str,
        status: str | None = None,
        severity: str | None = None,
        detection_type: str | None = None,
        page: int = 1,
        per_page: int = 20,
    ) -> tuple[list[Alert], int]:
        """List alerts with filtering and pagination."""
        query = select(Alert).where(Alert.organization_id == organization_id)

        if status:
            query = query.where(Alert.status == status)
        if severity:
            query = query.where(Alert.severity == severity)
        if detection_type:
            query = query.where(Alert.detection_type == detection_type)

        # Count total
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.session.execute(count_query)
        total = total_result.scalar() or 0

        # Paginate
        query = query.order_by(Alert.created_at.desc())
        query = query.offset((page - 1) * per_page).limit(per_page)

        result = await self.session.execute(query)
        alerts = list(result.scalars().all())

        return alerts, total

    async def update_status(self, alert_id: str, update: AlertUpdate) -> Alert | None:
        """Update an alert's status."""
        alert = await self.get_by_id(alert_id)
        if not alert:
            return None

        alert.status = update.status
        if update.resolved_by:
            alert.resolved_by = update.resolved_by
        if update.status == "resolved":
            alert.resolved_at = datetime.now(UTC)

        await self.session.flush()
        return alert

    async def get_stats(self, organization_id: str) -> AlertStats:
        """Compute aggregate alert statistics."""
        base = select(Alert).where(Alert.organization_id == organization_id)

        # Total
        total_result = await self.session.execute(
            select(func.count()).select_from(base.subquery())
        )
        total = total_result.scalar() or 0

        # By status
        by_status = await self._count_by_column(base, Alert.status)
        by_severity = await self._count_by_column(base, Alert.severity)
        by_type = await self._count_by_column(base, Alert.detection_type)

        # Last 24h
        cutoff = datetime.now(UTC) - timedelta(hours=24)
        recent_q = select(func.count()).select_from(
            base.where(Alert.created_at >= cutoff).subquery()
        )
        recent_result = await self.session.execute(recent_q)
        recent_24h = recent_result.scalar() or 0

        # Trend (last 7 days)
        trend: dict[str, Any] = {}
        for days_ago in range(7):
            day_start = datetime.now(UTC).replace(
                hour=0, minute=0, second=0, microsecond=0
            ) - timedelta(days=days_ago)
            day_end = day_start + timedelta(days=1)
            day_q = select(func.count()).select_from(
                base.where(
                    Alert.created_at >= day_start,
                    Alert.created_at < day_end,
                ).subquery()
            )
            day_result = await self.session.execute(day_q)
            trend[day_start.strftime("%Y-%m-%d")] = day_result.scalar() or 0

        return AlertStats(
            total=total,
            by_status=by_status,
            by_severity=by_severity,
            by_detection_type=by_type,
            recent_24h=recent_24h,
            trend=trend,
        )

    async def _count_by_column(self, base_query: Any, column: Any) -> dict[str, int]:
        """Helper to count grouped by a column."""
        query = select(column, func.count()).select_from(
            base_query.subquery()
        ).group_by(column)
        # Rebuild: we need to query from Alert directly with grouped counts
        # Simplified approach for SQLite compatibility:
        result = await self.session.execute(
            select(column, func.count(Alert.id)).group_by(column)
        )
        return {row[0]: row[1] for row in result.all()}
