"""Audit log endpoints."""

from __future__ import annotations

import json
import math

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.schemas.analytics import AuditLogEntry, AuditLogListResponse
from backend.app.services.audit_service import AuditService

router = APIRouter(prefix="/audit", tags=["Audit"])


@router.get(
    "",
    response_model=AuditLogListResponse,
    status_code=status.HTTP_200_OK,
    summary="List audit log entries",
)
async def list_audit_logs(
    action: str | None = None,
    resource_type: str | None = None,
    page: int = 1,
    per_page: int = 50,
    db: AsyncSession = Depends(get_db),
) -> AuditLogListResponse:
    """Retrieve paginated audit log entries with optional filtering."""
    service = AuditService(db)
    entries, total = await service.list_entries(
        action=action,
        resource_type=resource_type,
        page=page,
        per_page=per_page,
    )

    items = []
    for entry in entries:
        details = None
        if entry.details_json:
            try:
                details = json.loads(entry.details_json)
            except json.JSONDecodeError:
                details = None

        items.append(
            AuditLogEntry(
                id=entry.id,
                organization_id=entry.organization_id,
                actor=entry.actor,
                action=entry.action,
                resource_type=entry.resource_type,
                resource_id=entry.resource_id,
                details=details,
                ip_address=entry.ip_address,
                user_agent=entry.user_agent,
                created_at=entry.created_at,
            )
        )

    return AuditLogListResponse(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        pages=math.ceil(total / per_page) if total > 0 else 0,
    )
