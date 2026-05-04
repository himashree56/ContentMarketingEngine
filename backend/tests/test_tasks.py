"""
tests/test_tasks.py — Unit tests for tasks.generate_content.

The Celery task function is called directly by extracting the underlying
callable via `.run`, bypassing the broker entirely.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from services.text_service import TextGenerationError

# ---------------------------------------------------------------------------
# Shared data
# ---------------------------------------------------------------------------

_VALID_TEXT = {
    "blog_post": "Long blog post content here " * 10,
    "tweets": ["tweet1", "tweet2", "tweet3"],
    "seo_tags": ["eco", "green", "sustainable", "sneaker", "fashion"],
}
_IMAGE_URL = "https://img.test/eco.png"


def _run_task(brief: str = "eco sneakers") -> dict:
    """Call generate_content directly without going through a Celery broker.

    Celery's ``bind=True`` automatically binds the task instance as ``self``
    when calling ``.run()`` directly — no need to pass a mock.
    """
    from tasks import generate_content

    # .run() is the raw underlying function; Celery fills in `self` automatically
    return generate_content.run(brief)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_task_returns_full_result():
    """Task returns all content fields including image_url."""
    with (
        patch("tasks.generate_text", new_callable=AsyncMock, return_value=_VALID_TEXT),
        patch("tasks.generate_image", new_callable=AsyncMock, return_value=_IMAGE_URL),
    ):
        result = _run_task()

    assert result["blog_post"] == _VALID_TEXT["blog_post"]
    assert result["tweets"] == _VALID_TEXT["tweets"]
    assert result["seo_tags"] == _VALID_TEXT["seo_tags"]
    assert result["image_url"] == _IMAGE_URL


def test_task_degrades_gracefully_without_image():
    """Task continues with image_url=None when image_service returns None."""
    with (
        patch("tasks.generate_text", new_callable=AsyncMock, return_value=_VALID_TEXT),
        patch("tasks.generate_image", new_callable=AsyncMock, return_value=None),
    ):
        result = _run_task()

    assert result["image_url"] is None
    assert result["blog_post"] == _VALID_TEXT["blog_post"]


def test_task_fails_on_text_error():
    """TextGenerationError propagates out of the task so Celery marks FAILURE."""
    with (
        patch(
            "tasks.generate_text",
            new_callable=AsyncMock,
            side_effect=TextGenerationError("LLM down"),
        ),
        patch("tasks.generate_image", new_callable=AsyncMock, return_value=None),
    ):
        with pytest.raises(TextGenerationError):
            _run_task()


def test_task_degrades_gracefully_on_image_exception():
    """RuntimeError from image_service results in image_url=None, not a crash."""
    with (
        patch("tasks.generate_text", new_callable=AsyncMock, return_value=_VALID_TEXT),
        patch(
            "tasks.generate_image",
            new_callable=AsyncMock,
            side_effect=RuntimeError("GPU OOM"),
        ),
    ):
        result = _run_task()

    assert result["image_url"] is None
    assert len(result["tweets"]) == 3
