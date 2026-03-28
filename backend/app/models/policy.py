"""Content safety policy model with YAML-based rules."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base


class Policy(Base):
    """Configurable content safety policy with YAML-based rule definitions."""

    __tablename__ = "policies"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    rules_yaml: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    priority: Mapped[int] = mapped_column(default=0)
    action: Mapped[str] = mapped_column(
        String(50), nullable=False, default="flag"
    )  # flag, block, redact, alert
    prompt_injection_threshold: Mapped[float] = mapped_column(Float, default=0.7)
    toxicity_threshold: Mapped[float] = mapped_column(Float, default=0.6)
    pii_action: Mapped[str] = mapped_column(
        String(50), nullable=False, default="redact"
    )  # redact, block, flag
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    # Relationships
    organization: Mapped[Organization] = relationship("Organization", back_populates="policies")

    def __repr__(self) -> str:
        return f"<Policy(id={self.id!r}, name={self.name!r})>"
