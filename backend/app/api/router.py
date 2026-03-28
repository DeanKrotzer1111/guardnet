"""Central API router that mounts all endpoint routers."""

from __future__ import annotations

from fastapi import APIRouter

from backend.app.api.endpoints.alerts import router as alerts_router
from backend.app.api.endpoints.analytics import router as analytics_router
from backend.app.api.endpoints.audit import router as audit_router
from backend.app.api.endpoints.keys import router as keys_router
from backend.app.api.endpoints.policies import router as policies_router
from backend.app.api.endpoints.scan import router as scan_router
from backend.app.api.endpoints.websocket import router as ws_router

api_router = APIRouter(prefix="/api")

api_router.include_router(scan_router)
api_router.include_router(policies_router)
api_router.include_router(alerts_router)
api_router.include_router(keys_router)
api_router.include_router(analytics_router)
api_router.include_router(audit_router)
api_router.include_router(ws_router)
