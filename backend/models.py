"""
models.py — Pydantic v2 request / response models with field-level validation.
"""
from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, Field, field_validator, model_validator


# ---------------------------------------------------------------------------
# Request
# ---------------------------------------------------------------------------


class GenerateRequest(BaseModel):
    """Body for POST /generate."""

    brief: Annotated[str, Field(description="Product / campaign brief.")]

    @field_validator("brief", mode="before")
    @classmethod
    def _validate_brief(cls, v: object) -> str:
        if not isinstance(v, str):
            raise ValueError("brief must be a string")
        v = v.strip()
        if not v:
            raise ValueError("brief must not be empty")
        if len(v) > 2000:
            raise ValueError("brief must be at most 2 000 characters")
        return v


# ---------------------------------------------------------------------------
# Response
# ---------------------------------------------------------------------------


class GenerateResponse(BaseModel):
    """Immediate 202 response after task is queued."""

    task_id: str


class ContentResult(BaseModel):
    """Final generation result stored in Celery backend."""

    blog_post: str
    tweets: list[str]
    seo_tags: list[str]
    image_url: str | None

    @field_validator("tweets")
    @classmethod
    def _check_tweets(cls, v: list[str]) -> list[str]:
        if len(v) < 1:
            raise ValueError("tweets must contain at least 1 item")
        return v

    @field_validator("seo_tags")
    @classmethod
    def _check_seo_tags(cls, v: list[str]) -> list[str]:
        if len(v) < 1:
            raise ValueError("seo_tags must contain at least 1 item")
        return v


class StatusResponse(BaseModel):
    """Response for GET /status/{task_id}."""

    status: Literal["pending", "processing", "done", "failed"]
    result: ContentResult | None = None
    error: str | None = None
