"""API key management service."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.security import generate_api_key, hash_api_key
from backend.app.models.api_key import ApiKey
from backend.app.schemas.api_key import ApiKeyCreate, ApiKeyResponse, ApiKeyUpdate


class ApiKeyService:
    """Manages API key CRUD operations and validation."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self, organization_id: str, data: ApiKeyCreate
    ) -> ApiKeyResponse:
        """Generate a new API key and store its hash."""
        raw_key = generate_api_key()
        key_hash = hash_api_key(raw_key)
        key_prefix = raw_key[:6]

        expires_at = None
        if data.expires_in_days:
            expires_at = datetime.now(UTC) + timedelta(days=data.expires_in_days)

        api_key = ApiKey(
            id=str(uuid.uuid4()),
            organization_id=organization_id,
            name=data.name,
            key_hash=key_hash,
            key_prefix=key_prefix,
            scopes=json.dumps(data.scopes) if data.scopes else None,
            rate_limit=data.rate_limit,
            expires_at=expires_at,
        )
        self.session.add(api_key)
        await self.session.flush()

        return ApiKeyResponse(
            id=api_key.id,
            name=api_key.name,
            key=raw_key,
            key_prefix=key_prefix,
            scopes=data.scopes,
            rate_limit=api_key.rate_limit,
            is_active=api_key.is_active,
            expires_at=api_key.expires_at,
            created_at=api_key.created_at,
        )

    async def validate_key(self, raw_key: str) -> ApiKey | None:
        """Validate an API key and return the associated record if valid."""
        key_hash = hash_api_key(raw_key)
        result = await self.session.execute(
            select(ApiKey).where(
                ApiKey.key_hash == key_hash,
                ApiKey.is_active.is_(True),
            )
        )
        api_key = result.scalar_one_or_none()

        if api_key is None:
            return None

        # Check expiration
        if api_key.expires_at and api_key.expires_at < datetime.now(UTC):
            return None

        # Update last used
        api_key.last_used_at = datetime.now(UTC)
        await self.session.flush()

        return api_key

    async def list_keys(self, organization_id: str) -> list[ApiKey]:
        """List all API keys for an organization."""
        result = await self.session.execute(
            select(ApiKey)
            .where(ApiKey.organization_id == organization_id)
            .order_by(ApiKey.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_by_id(self, key_id: str) -> ApiKey | None:
        """Retrieve an API key by ID."""
        result = await self.session.execute(select(ApiKey).where(ApiKey.id == key_id))
        return result.scalar_one_or_none()

    async def update(self, key_id: str, data: ApiKeyUpdate) -> ApiKey | None:
        """Update API key settings."""
        api_key = await self.get_by_id(key_id)
        if not api_key:
            return None

        if data.name is not None:
            api_key.name = data.name
        if data.scopes is not None:
            api_key.scopes = json.dumps(data.scopes)
        if data.rate_limit is not None:
            api_key.rate_limit = data.rate_limit
        if data.is_active is not None:
            api_key.is_active = data.is_active

        await self.session.flush()
        return api_key

    async def revoke(self, key_id: str) -> bool:
        """Revoke (deactivate) an API key."""
        api_key = await self.get_by_id(key_id)
        if not api_key:
            return False
        api_key.is_active = False
        await self.session.flush()
        return True
