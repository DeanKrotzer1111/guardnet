"""Tests for the audit service."""

from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.services.audit_service import AuditService


class TestAuditService:
    """Test audit log creation and querying."""

    @pytest.mark.asyncio
    async def test_create_audit_entry(self, db_session: AsyncSession) -> None:
        service = AuditService(db_session)
        entry = await service.log(
            action="scan",
            resource_type="content",
            actor="api-key-123",
            details={"risk_score": 0.95},
        )
        assert entry.id is not None
        assert entry.action == "scan"
        assert entry.actor == "api-key-123"

    @pytest.mark.asyncio
    async def test_list_entries_empty(self, db_session: AsyncSession) -> None:
        service = AuditService(db_session)
        entries, total = await service.list_entries()
        assert total == 0
        assert entries == []

    @pytest.mark.asyncio
    async def test_list_entries_with_data(self, db_session: AsyncSession) -> None:
        service = AuditService(db_session)
        await service.log(action="scan", resource_type="content", actor="sys")
        await service.log(action="policy.create", resource_type="policy", actor="sys")
        entries, total = await service.list_entries()
        assert total == 2

    @pytest.mark.asyncio
    async def test_filter_by_action(self, db_session: AsyncSession) -> None:
        service = AuditService(db_session)
        await service.log(action="scan", resource_type="content", actor="sys")
        await service.log(action="policy.create", resource_type="policy", actor="sys")
        entries, total = await service.list_entries(action="scan")
        assert total == 1
        assert entries[0].action == "scan"
