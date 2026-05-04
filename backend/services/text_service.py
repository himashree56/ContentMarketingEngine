"""
services/text_service.py — Async OpenRouter API call for content generation.

Retry logic: up to 3 attempts with 2-second back-off.
Custom exception: TextGenerationError.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time

import httpx

from config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
_MODEL = "meta-llama/llama-3.3-70b-instruct"
_MAX_ATTEMPTS = 3
_BACKOFF_SECONDS = 2
_TIMEOUT_SECONDS = 120.0
_REQUIRED_KEYS = {"blog_post", "tweets", "seo_tags"}

_SYSTEM_PROMPT = (
    "You are a marketing assistant. You MUST respond with ONLY a JSON object. "
    "Example Response:\n"
    '{"blog_post": "Detailed post here...", "tweets": ["tweet1", "tweet2", "tweet3"], "seo_tags": ["tag1", "tag2"]}'
)

_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


# ---------------------------------------------------------------------------
# Custom exception
# ---------------------------------------------------------------------------


class TextGenerationError(Exception):
    """Raised when text generation fails after all retries."""

    def __init__(self, message: str, attempt: int = 0) -> None:
        super().__init__(message)
        self.attempt = attempt


# ---------------------------------------------------------------------------
# Main function
# ---------------------------------------------------------------------------


async def generate_text(brief: str) -> dict:
    """Call OpenRouter and return parsed content dict.

    Retries up to ``_MAX_ATTEMPTS`` times on ``httpx`` errors or JSON parse
    errors before raising :class:`TextGenerationError`.

    Parameters
    ----------
    brief:
        The raw product / campaign brief from the user.

    Returns
    -------
    dict
        Parsed JSON with keys ``blog_post``, ``tweets``, ``seo_tags``.

    Raises
    ------
    TextGenerationError
        On final failure (network, JSON, or missing keys).
    """
    last_error: Exception | None = None

    for attempt in range(1, _MAX_ATTEMPTS + 1):
        try:
            raw = await _call_api(brief)
            logger.info("Raw response from LLM: %s", raw)
            cleaned = _strip_fences(raw)
            data = json.loads(cleaned)
        except httpx.HTTPError as exc:
            logger.warning("Attempt %d/%d — httpx error: %s", attempt, _MAX_ATTEMPTS, exc)
            last_error = exc
            if attempt < _MAX_ATTEMPTS:
                await asyncio.sleep(_BACKOFF_SECONDS)
            continue
        except json.JSONDecodeError as exc:
            logger.warning(
                "Attempt %d/%d — JSON parse error: %s | raw snippet: %.200s",
                attempt,
                _MAX_ATTEMPTS,
                exc,
                raw[:200] if "raw" in dir() else "<unavailable>",
            )
            last_error = exc
            if attempt < _MAX_ATTEMPTS:
                await asyncio.sleep(_BACKOFF_SECONDS)
            continue

        # Validate required keys
        missing = _REQUIRED_KEYS - data.keys()
        if missing:
            logger.error("Response missing required keys: %s", missing)
            raise TextGenerationError("Missing required keys", attempt=attempt)

        logger.info("Text generation succeeded on attempt %d", attempt)
        return data

    raise TextGenerationError(
        f"Text generation failed after {_MAX_ATTEMPTS} attempts: {last_error}",
        attempt=_MAX_ATTEMPTS,
    ) from last_error


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


async def _call_api(brief: str) -> str:
    """Fire the HTTP request and return raw response text."""
    logger.info("Calling LLM provider: %s", settings.LLM_PROVIDER)
    if settings.LLM_PROVIDER == "ollama":
        url = f"{settings.OLLAMA_BASE_URL}/api/chat"
        logger.info("Ollama URL: %s", url)
        payload = {
            "model": settings.OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": _SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Create content for this product/campaign brief: {brief}",
                },
            ],
            "stream": False,
            "options": {
                "temperature": 0.7,
                "num_predict": 1500,
            }
        }
        async with httpx.AsyncClient(timeout=_TIMEOUT_SECONDS) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            body = response.json()
            return body["message"]["content"]
    else:
        # OpenRouter (OpenAI-compatible)
        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": settings.OPENROUTER_MODEL,
            "messages": [
                {"role": "system", "content": _SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Create content for this product/campaign brief: {brief}",
                },
            ],
            "temperature": 0.7,
            "max_tokens": 1500,
        }

        async with httpx.AsyncClient(timeout=_TIMEOUT_SECONDS) as client:
            response = await client.post(_OPENROUTER_URL, headers=headers, json=payload)
            response.raise_for_status()
            body = response.json()
            return body["choices"][0]["message"]["content"]


def _strip_fences(raw: str) -> str:
    """Remove leading/trailing markdown code fences and extract JSON object."""
    # First, strip markdown fences
    cleaned = _FENCE_RE.sub("", raw.strip()).strip()
    
    # If it's still not valid JSON (e.g. has conversational filler), try extracting via regex
    if not (cleaned.startswith("{") and cleaned.endswith("}")):
        match = re.search(r"(\{.*\})", cleaned, re.DOTALL)
        if match:
            cleaned = match.group(1)
            
    return cleaned
