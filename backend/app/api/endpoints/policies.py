"""Policy management endpoints."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.models.policy import Policy
from backend.app.schemas.policy import PolicyCreate, PolicyResponse, PolicyUpdate
from backend.app.services.policy_service import PolicyEngine

router = APIRouter(prefix="/policies", tags=["Policies"])

# Default org for demo mode
DEMO_ORG_ID = "demo-org-001"


@router.get("", response_model=list[PolicyResponse], summary="List all policies")
async def list_policies(
    db: AsyncSession = Depends(get_db),
) -> list[PolicyResponse]:
    """List all content safety policies."""
    result = await db.execute(
        select(Policy).order_by(Policy.priority.desc(), Policy.created_at.desc())
    )
    policies = result.scalars().all()
    return [PolicyResponse.model_validate(p) for p in policies]


@router.get("/{policy_id}", response_model=PolicyResponse, summary="Get policy by ID")
async def get_policy(
    policy_id: str,
    db: AsyncSession = Depends(get_db),
) -> PolicyResponse:
    """Retrieve a single policy by ID."""
    result = await db.execute(select(Policy).where(Policy.id == policy_id))
    policy = result.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Policy not found")
    return PolicyResponse.model_validate(policy)


@router.post(
    "",
    response_model=PolicyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new policy",
)
async def create_policy(
    data: PolicyCreate,
    db: AsyncSession = Depends(get_db),
) -> PolicyResponse:
    """Create a new content safety policy with YAML-based rules."""
    # Validate YAML
    valid, error = PolicyEngine.validate_yaml(data.rules_yaml)
    if not valid:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid policy YAML: {error}",
        )

    now = datetime.now(UTC)
    policy = Policy(
        id=str(uuid.uuid4()),
        organization_id=DEMO_ORG_ID,
        name=data.name,
        description=data.description,
        rules_yaml=data.rules_yaml,
        is_active=data.is_active,
        priority=data.priority,
        action=data.action,
        prompt_injection_threshold=data.prompt_injection_threshold,
        toxicity_threshold=data.toxicity_threshold,
        pii_action=data.pii_action,
        created_at=now,
        updated_at=now,
    )
    db.add(policy)
    await db.flush()
    return PolicyResponse.model_validate(policy)


@router.put("/{policy_id}", response_model=PolicyResponse, summary="Update a policy")
async def update_policy(
    policy_id: str,
    data: PolicyUpdate,
    db: AsyncSession = Depends(get_db),
) -> PolicyResponse:
    """Update an existing policy."""
    result = await db.execute(select(Policy).where(Policy.id == policy_id))
    policy = result.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Policy not found")

    if data.rules_yaml is not None:
        valid, error = PolicyEngine.validate_yaml(data.rules_yaml)
        if not valid:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid policy YAML: {error}",
            )

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(policy, field, value)
    policy.updated_at = datetime.now(UTC)

    await db.flush()
    return PolicyResponse.model_validate(policy)


@router.delete("/{policy_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a policy")
async def delete_policy(
    policy_id: str,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a content safety policy."""
    result = await db.execute(select(Policy).where(Policy.id == policy_id))
    policy = result.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Policy not found")
    await db.delete(policy)


@router.post(
    "/validate",
    status_code=status.HTTP_200_OK,
    summary="Validate policy YAML",
)
async def validate_policy_yaml(data: PolicyCreate) -> dict[str, bool | str | None]:
    """Validate policy YAML syntax without creating a policy."""
    valid, error = PolicyEngine.validate_yaml(data.rules_yaml)
    return {"valid": valid, "error": error}
