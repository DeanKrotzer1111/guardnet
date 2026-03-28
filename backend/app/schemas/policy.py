"""Schemas for content policy management."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class PolicyCreate(BaseModel):
    """Request to create a new content safety policy."""

    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    rules_yaml: str = Field(..., description="YAML-formatted policy rules")
    is_active: bool = True
    priority: int = Field(0, ge=0, le=1000)
    action: str = Field("flag", pattern=r"^(flag|block|redact|alert)$")
    prompt_injection_threshold: float = Field(0.7, ge=0.0, le=1.0)
    toxicity_threshold: float = Field(0.6, ge=0.0, le=1.0)
    pii_action: str = Field("redact", pattern=r"^(redact|block|flag)$")


class PolicyUpdate(BaseModel):
    """Request to update an existing policy."""

    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    rules_yaml: str | None = None
    is_active: bool | None = None
    priority: int | None = Field(None, ge=0, le=1000)
    action: str | None = Field(None, pattern=r"^(flag|block|redact|alert)$")
    prompt_injection_threshold: float | None = Field(None, ge=0.0, le=1.0)
    toxicity_threshold: float | None = Field(None, ge=0.0, le=1.0)
    pii_action: str | None = Field(None, pattern=r"^(redact|block|flag)$")


class PolicyResponse(BaseModel):
    """Policy response model."""

    id: str
    organization_id: str
    name: str
    description: str | None
    rules_yaml: str
    is_active: bool
    priority: int
    action: str
    prompt_injection_threshold: float
    toxicity_threshold: float
    pii_action: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
