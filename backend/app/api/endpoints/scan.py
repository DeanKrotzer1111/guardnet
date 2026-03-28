"""Content scanning endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from backend.app.schemas.scan import ScanRequest, ScanResponse
from backend.app.services.scan_service import ScanService

router = APIRouter(prefix="/scan", tags=["Scan"])

scan_service = ScanService()


@router.post(
    "",
    response_model=ScanResponse,
    status_code=status.HTTP_200_OK,
    summary="Scan content for safety threats",
    description=(
        "Analyze text content for prompt injection, PII, toxicity, and hallucination risk. "
        "Returns detailed detection results with confidence scores, severity levels, "
        "and optional PII redaction."
    ),
)
async def scan_content(request: ScanRequest) -> ScanResponse:
    """Run a comprehensive content safety scan."""
    try:
        return await scan_service.scan(request)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Scan failed: {str(e)}",
        ) from e


@router.post(
    "/quick",
    response_model=ScanResponse,
    status_code=status.HTTP_200_OK,
    summary="Quick content safety check",
    description="Lightweight scan running only prompt injection and PII detection.",
)
async def quick_scan(request: ScanRequest) -> ScanResponse:
    """Run a quick scan with only prompt injection and PII detectors."""
    request.detectors = ["prompt_injection", "pii"]
    return await scan_service.scan(request)
