"""
tasks.py — Celery task: generate_content.

Runs text generation and image generation concurrently.  Image failures are
gracefully degraded (image_url = None); text failures propagate so Celery
marks the task FAILURE.
"""
from __future__ import annotations

import asyncio
import logging

from worker import celery_app
from services.text_service import generate_text, TextGenerationError
from services.image_service import generate_image

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="tasks.generate_content")
def generate_content(self, brief: str) -> dict:
    """Generate blog post, tweets, SEO tags, and an image for the given brief.

    Parameters
    ----------
    brief:
        Product / campaign description supplied by the user.

    Returns
    -------
    dict
        Matches the :class:`~models.ContentResult` schema:
        ``{blog_post, tweets, seo_tags, image_url}``.

    Raises
    ------
    RuntimeError
        Raised so Celery marks the task FAILURE when text generation fails.
    """

    async def _gather() -> tuple[dict, str | None]:
        """Run both services concurrently."""
        text_coro = generate_text(brief)
        image_coro = generate_image(brief)
        results = await asyncio.gather(text_coro, image_coro, return_exceptions=True)
        return results[0], results[1]

    text_result, image_result = asyncio.run(_gather())

    # ── Handle text failure ─────────────────────────────────────────────────
    if isinstance(text_result, BaseException):
        error_msg = str(text_result)
        logger.error("Text generation failed: %s", error_msg)
        raise RuntimeError(error_msg)  # Celery will record this as FAILURE automatically

    # ── Handle image failure (graceful degradation) ─────────────────────────
    if isinstance(image_result, BaseException):
        logger.warning(
            "Image generation raised unexpectedly (degrading gracefully): %s",
            image_result,
        )
        image_url: str | None = None
    elif image_result is None:
        logger.warning("Image generation returned None — continuing without image.")
        image_url = None
    else:
        image_url = image_result

    return {
        "blog_post": text_result["blog_post"],
        "tweets": text_result["tweets"],
        "seo_tags": text_result["seo_tags"],
        "image_url": image_url,
    }
