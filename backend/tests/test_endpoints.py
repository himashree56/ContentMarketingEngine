"""
tests/test_endpoints.py — Integration tests for FastAPI endpoints.

Uses httpx.AsyncClient with the FastAPI test app. All external dependencies
(Celery, Redis) are mocked.

Compatible with pytest-asyncio >= 1.x (asyncio_mode=auto set in pytest.ini).
"""
from __future__ import annotations

import os
from unittest.mock import MagicMock, patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

# Patch env before importing main so Settings() doesn't raise on missing key
os.environ.setdefault("OPENROUTER_API_KEY", "test-key-for-unit-tests")

from main import app  # noqa: E402

# ---------------------------------------------------------------------------
# Shared fixtures & data
# ---------------------------------------------------------------------------

_VALID_RESULT = {
    "blog_post": "Great blog " * 20,
    "tweets": ["tweet1", "tweet2", "tweet3"],
    "seo_tags": ["eco", "green", "sustainable", "sneaker", "fashion"],
    "image_url": "https://img.test/eco.png",
}


@pytest_asyncio.fixture
async def client():
    """Provide an async test client for the FastAPI app."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac


# ---------------------------------------------------------------------------
# /generate
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_post_generate_returns_202_with_task_id(client):
    mock_task = MagicMock()
    mock_task.id = "test-task-id"

    with patch("main.generate_content") as mock_gc:
        mock_gc.delay.return_value = mock_task
        response = await client.post("/generate", json={"brief": "eco sneakers"})

    assert response.status_code == 202
    assert response.json() == {"task_id": "test-task-id"}


@pytest.mark.asyncio
async def test_post_generate_422_on_empty_brief(client):
    response = await client.post("/generate", json={"brief": "   "})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_post_generate_422_on_missing_brief(client):
    response = await client.post("/generate", json={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_post_generate_422_on_brief_too_long(client):
    response = await client.post("/generate", json={"brief": "x" * 2001})
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# /status
# ---------------------------------------------------------------------------


def _mock_async_result(state: str, result=None):
    mock = MagicMock()
    mock.state = state
    mock.result = result
    return mock


@pytest.mark.asyncio
async def test_get_status_pending(client):
    with patch("main.AsyncResult", return_value=_mock_async_result("PENDING")):
        response = await client.get("/status/abc12345-1234-1234-1234-abcdef123456")
    assert response.status_code == 200
    assert response.json()["status"] == "pending"


@pytest.mark.asyncio
async def test_get_status_processing(client):
    with patch("main.AsyncResult", return_value=_mock_async_result("STARTED")):
        response = await client.get("/status/abc12345-1234-1234-1234-abcdef123456")
    assert response.status_code == 200
    assert response.json()["status"] == "processing"


@pytest.mark.asyncio
async def test_get_status_done(client):
    with patch("main.AsyncResult", return_value=_mock_async_result("SUCCESS", _VALID_RESULT)):
        response = await client.get("/status/abc12345-1234-1234-1234-abcdef123456")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "done"
    assert body["result"]["blog_post"] == _VALID_RESULT["blog_post"]
    assert len(body["result"]["tweets"]) == 3


@pytest.mark.asyncio
async def test_get_status_failed(client):
    with patch(
        "main.AsyncResult",
        return_value=_mock_async_result("FAILURE", Exception("boom")),
    ):
        response = await client.get("/status/abc12345-1234-1234-1234-abcdef123456")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "failed"
    assert body["error"] == "boom"


@pytest.mark.asyncio
async def test_get_status_no_raw_traceback(client):
    """Response body must never expose Python tracebacks."""

    def raise_internal(*args, **kwargs):
        raise RuntimeError("Something broke internally")

    with patch("main.AsyncResult", side_effect=raise_internal):
        response = await client.get("/status/abc12345-1234-1234-1234-abcdef123456")

    assert "Traceback" not in response.text


# ---------------------------------------------------------------------------
# /health
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_health_endpoint_ok(client):
    mock_redis = MagicMock()
    mock_redis.ping.return_value = True

    with patch("main.redis_lib.from_url", return_value=mock_redis):
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "redis": "connected"}


@pytest.mark.asyncio
async def test_health_endpoint_redis_down(client):
    mock_redis = MagicMock()
    mock_redis.ping.side_effect = Exception("Connection refused")

    with patch("main.redis_lib.from_url", return_value=mock_redis):
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "redis": "disconnected"}
