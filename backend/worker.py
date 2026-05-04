"""
worker.py — Celery application definition.

Import this module (and ``celery_app``) wherever Celery infrastructure is needed.
The actual tasks live in tasks.py.
"""
from __future__ import annotations

from celery import Celery

from config import settings

celery_app = Celery(
    "content_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["tasks"],
)

celery_app.conf.task_track_started = True

# Optional but useful defaults for production robustness
celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    # Don't store results indefinitely — 24 hours is plenty
    result_expires=86400,
)
