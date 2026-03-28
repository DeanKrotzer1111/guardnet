"""Alert model for threat detection events."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base


class Alert(Base):
    """Represents a content safety alert triggered by a detection engine."""

    __tablename__ = "alerts"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id"), nullable=False, index=True
    )
    detection_type: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # prompt_injection, pii, toxicity, hallucination
    severity: Mapped[str] = mapped_column(
        String(20), nullable=False, index=True
    )  # low, medium, high, critical
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="open", index=True
    )  # open, acknowledged, dismissed, escalated, resolved
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    matched_patterns: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON
    api_key_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("api_keys.id"), nullable=True
    )
    resolved_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True
    )

    # Relationships
    organization: Mapped[Organization] = relationship("Organization", back_populates="alerts")

    def __repr__(self) -> str:
        return (
            f"<Alert(id={self.id!r}, type={self.detection_type!r}, "
            f"severity={self.severity!r})>"
        )
