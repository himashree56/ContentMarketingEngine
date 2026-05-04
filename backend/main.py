"""
main.py — FastAPI application with all endpoints.

Endpoints
---------
POST /generate       Queue a content-generation task.
GET  /status/{id}    Poll task status.
GET  /health         Liveness + Redis connectivity check.
"""
from __future__ import annotations

import logging
import re
import uuid

import redis as redis_lib
from celery.result import AsyncResult
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.requests import Request

from config import settings
from models import (
    ContentResult,
    GenerateRequest,
    GenerateResponse,
    StatusResponse,
)
from tasks import generate_content

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Content Generator API",
    description="AI-powered content marketing asset generator.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rough UUID-like pattern check (at least 8 hex chars separated by hyphens or plain)
_TASK_ID_RE = re.compile(r"^[0-9a-f\-]{8,}$", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Global exception handler — no raw tracebacks in responses
# ---------------------------------------------------------------------------


@app.exception_handler(Exception)
async def _global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@app.post("/generate", response_model=GenerateResponse, status_code=202)
async def post_generate(request: GenerateRequest) -> GenerateResponse:
    """Queue a content-generation task and return the task ID.

    Returns 422 automatically when Pydantic validation fails.
    """
    task = generate_content.delay(request.brief)
    logger.info("Queued task %s for brief: %.80s", task.id, request.brief)
    return GenerateResponse(task_id=task.id)


@app.get("/status/{task_id}", response_model=StatusResponse)
async def get_status(task_id: str) -> StatusResponse:
    """Return the current state of a generation task.

    Returns 404 when the task_id format is clearly invalid (not UUID-like).
    Never exposes raw tracebacks.
    """
    if not _TASK_ID_RE.match(task_id):
        raise HTTPException(status_code=404, detail="Invalid task ID format")

    try:
        task = AsyncResult(task_id)
        state = task.state

        if state == "PENDING":
            return StatusResponse(status="pending")

        if state == "STARTED":
            return StatusResponse(status="processing")

        if state == "SUCCESS":
            result = ContentResult(**task.result)
            return StatusResponse(status="done", result=result)

        if state == "FAILURE":
            error_msg = str(task.result) if task.result else "Unknown error"
            return StatusResponse(status="failed", error=error_msg)

        if state == "REVOKED":
            return StatusResponse(status="failed", error="Task was cancelled")

        # Any other state (RETRY, etc.) → treat as pending
        return StatusResponse(status="pending")

    except Exception as exc:  # noqa: BLE001
        logger.error("Error fetching status for task %s: %s (type: %s)", task_id, exc, type(exc), exc_info=True)
        # Return a safe 200 — no traceback in body
        return StatusResponse(status="failed", error=f"Internal status error: {type(exc).__name__}")


@app.get("/health")
async def health_check() -> dict:
    """Liveness probe with Redis connectivity check."""
    redis_status = "disconnected"
    try:
        r = redis_lib.from_url(settings.REDIS_URL)
        r.ping()
        redis_status = "connected"
    except Exception:  # noqa: BLE001
        logger.warning("Redis ping failed during health check.")

    return {"status": "ok", "redis": redis_status}
