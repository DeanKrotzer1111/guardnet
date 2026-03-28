"""API key management endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.database import get_db
from backend.app.schemas.api_key import (
    ApiKeyCreate,
    ApiKeyListItem,
    ApiKeyResponse,
    ApiKeyUpdate,
)
from backend.app.services.api_key_service import ApiKeyService

router = APIRouter(prefix="/keys", tags=["API Keys"])

DEMO_ORG_ID = "demo-org-001"


@router.post(
    "",
    response_model=ApiKeyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new API key",
)
async def create_api_key(
    data: ApiKeyCreate,
    db: AsyncSession = Depends(get_db),
) -> ApiKeyResponse:
    """Generate a new API key. The full key is only shown once."""
    service = ApiKeyService(db)
    return await service.create(DEMO_ORG_ID, data)


@router.get("", response_model=list[ApiKeyListItem], summary="List API keys")
async def list_api_keys(
    db: AsyncSession = Depends(get_db),
) -> list[ApiKeyListItem]:
    """List all API keys (key values are masked)."""
    service = ApiKeyService(db)
    keys = await service.list_keys(DEMO_ORG_ID)
    return [ApiKeyListItem.model_validate(k) for k in keys]


@router.get("/{key_id}", response_model=ApiKeyListItem, summary="Get API key details")
async def get_api_key(
    key_id: str,
    db: AsyncSession = Depends(get_db),
) -> ApiKeyListItem:
    """Retrieve API key details (key value is masked)."""
    service = ApiKeyService(db)
    key = await service.get_by_id(key_id)
    if not key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="API key not found")
    return ApiKeyListItem.model_validate(key)


@router.patch("/{key_id}", response_model=ApiKeyListItem, summary="Update API key")
async def update_api_key(
    key_id: str,
    data: ApiKeyUpdate,
    db: AsyncSession = Depends(get_db),
) -> ApiKeyListItem:
    """Update API key settings."""
    service = ApiKeyService(db)
    key = await service.update(key_id, data)
    if not key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="API key not found")
    return ApiKeyListItem.model_validate(key)


@router.delete(
    "/{key_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Revoke API key",
)
async def revoke_api_key(
    key_id: str,
    db: AsyncSession = Depends(get_db),
) -> None:
    """Revoke (deactivate) an API key."""
    service = ApiKeyService(db)
    success = await service.revoke(key_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="API key not found")
