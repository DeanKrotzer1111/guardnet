"""GuardNet - Real-Time AI Content Safety API.

Production FastAPI application providing prompt injection detection,
PII redaction, toxicity scoring, and hallucination risk assessment.
"""

from __future__ import annotations

import time
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.api.middleware.rate_limiter import RateLimitMiddleware
from backend.app.api.router import api_router
from backend.app.core.config import get_settings
from backend.app.core.database import close_db, init_db

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan: startup and shutdown hooks."""
    # Startup
    await init_db()
    yield
    # Shutdown
    await close_db()


app = FastAPI(
    title="GuardNet",
    description=(
        "Real-Time AI Content Safety API. Detect prompt injection, "
        "PII leakage, toxic content, and hallucination risk in LLM interactions."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
    license_info={"name": "MIT", "url": "https://opensource.org/licenses/MIT"},
    contact={
        "name": "Dean Krotzer",
        "url": "https://github.com/DeanKrotzer1111/guardnet",
    },
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting
app.add_middleware(
    RateLimitMiddleware,
    max_requests=settings.rate_limit_requests,
    window_seconds=settings.rate_limit_window,
)

# Mount API routes
app.include_router(api_router)


@app.middleware("http")
async def add_timing_header(request: Request, call_next):  # type: ignore[no-untyped-def]
    """Add X-Process-Time header to every response."""
    start = time.monotonic()
    response = await call_next(request)
    elapsed_ms = (time.monotonic() - start) * 1000
    response.headers["X-Process-Time-Ms"] = f"{elapsed_ms:.2f}"
    return response


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    """Application health check endpoint."""
    return {
        "status": "healthy",
        "service": "guardnet",
        "version": "1.0.0",
    }


@app.get("/", tags=["Root"])
async def root() -> dict[str, str]:
    """Root endpoint with API info."""
    return {
        "service": "GuardNet",
        "version": "1.0.0",
        "docs": "/docs",
        "description": "Real-Time AI Content Safety API",
    }
