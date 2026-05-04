"""
tests/test_text_service.py — Unit tests for services/text_service.py.

All external HTTP calls are mocked; no real network traffic is made.
"""
from __future__ import annotations

import asyncio
import json
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from services.text_service import TextGenerationError, generate_text

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_VALID_PAYLOAD = {
    "blog_post": "A " * 200,
    "tweets": ["tweet1", "tweet2", "tweet3"],
    "seo_tags": ["tag1", "tag2", "tag3", "tag4", "tag5"],
}


def _make_response(content: str, status_code: int = 200) -> MagicMock:
    """Build a fake httpx.Response-like object."""
    mock_resp = MagicMock()
    mock_resp.status_code = status_code
    mock_resp.json.return_value = {
        "choices": [{"message": {"content": content}}]
    }
    mock_resp.raise_for_status = MagicMock()
    return mock_resp


def _patch_post(return_value=None, side_effect=None):
    """Patch httpx.AsyncClient.post."""
    if side_effect is not None:
        return patch(
            "httpx.AsyncClient.post",
            new_callable=AsyncMock,
            side_effect=side_effect,
        )
    return patch(
        "httpx.AsyncClient.post",
        new_callable=AsyncMock,
        return_value=return_value,
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_generate_text_success():
    """Happy path: returns dict with all required keys and correct lengths."""
    response = _make_response(json.dumps(_VALID_PAYLOAD))
    with _patch_post(return_value=response):
        result = await generate_text("eco sneakers")

    assert "blog_post" in result
    assert len(result["tweets"]) == 3
    assert len(result["seo_tags"]) == 5


@pytest.mark.asyncio
async def test_strips_markdown_fences():
    """JSON wrapped in ```json ... ``` fences is parsed correctly."""
    fenced = f"```json\n{json.dumps(_VALID_PAYLOAD)}\n```"
    response = _make_response(fenced)
    with _patch_post(return_value=response):
        result = await generate_text("eco sneakers")

    assert result["blog_post"] == _VALID_PAYLOAD["blog_post"]


@pytest.mark.asyncio
async def test_retries_on_http_error():
    """Retries twice on httpx errors then succeeds on the third attempt."""
    good_response = _make_response(json.dumps(_VALID_PAYLOAD))
    call_count = 0

    async def side_effect(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise httpx.HTTPError("connection reset")
        return good_response

    with patch("httpx.AsyncClient.post", new_callable=AsyncMock, side_effect=side_effect):
        with patch("asyncio.sleep", new_callable=AsyncMock):  # speed up back-off
            result = await generate_text("sneakers")

    assert call_count == 3
    assert "blog_post" in result


@pytest.mark.asyncio
async def test_raises_after_max_retries():
    """TextGenerationError is raised after all 3 attempts fail with httpx error."""
    with patch(
        "httpx.AsyncClient.post",
        new_callable=AsyncMock,
        side_effect=httpx.HTTPError("timeout"),
    ):
        with patch("asyncio.sleep", new_callable=AsyncMock):
            with pytest.raises(TextGenerationError):
                await generate_text("sneakers")


@pytest.mark.asyncio
async def test_raises_on_missing_keys():
    """TextGenerationError is raised when 'tweets' key is absent."""
    payload_missing_tweets = {"blog_post": "hello", "seo_tags": ["a", "b", "c", "d", "e"]}
    response = _make_response(json.dumps(payload_missing_tweets))
    with _patch_post(return_value=response):
        with pytest.raises(TextGenerationError, match="Missing required keys"):
            await generate_text("sneakers")


@pytest.mark.asyncio
async def test_raises_on_invalid_json():
    """TextGenerationError is raised when the LLM returns non-JSON content."""
    response = _make_response("not json at all")
    with _patch_post(return_value=response):
        with patch("asyncio.sleep", new_callable=AsyncMock):
            with pytest.raises(TextGenerationError):
                await generate_text("sneakers")


@pytest.mark.asyncio
async def test_timeout_respected():
    """httpx timeout fires during a hung request and triggers retry logic."""

    async def hanging_post(*args, **kwargs):
        # Simulate a very long request that triggers httpx timeout
        raise httpx.TimeoutException("timed out")

    with patch("httpx.AsyncClient.post", new_callable=AsyncMock, side_effect=hanging_post):
        with patch("asyncio.sleep", new_callable=AsyncMock):
            with pytest.raises(TextGenerationError):
                await generate_text("sneakers")
