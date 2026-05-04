"""
tests/test_image_service.py — Unit tests for services/image_service.py.

All subprocess calls are mocked; no real Node.js processes are spawned.
"""
from __future__ import annotations

import asyncio
import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from services.image_service import generate_image


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_proc(stdout: bytes, stderr: bytes = b"", returncode: int = 0) -> MagicMock:
    """Build a fake asyncio.subprocess.Process-like object."""
    proc = MagicMock()
    proc.communicate = AsyncMock(return_value=(stdout, stderr))
    proc.returncode = returncode
    return proc


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_generate_image_success():
    """Returns the image URL when Node outputs a valid success JSON."""
    proc = _make_proc(stdout=b'{"image_url":"https://img.test/x.png"}')
    with patch("asyncio.create_subprocess_exec", new_callable=AsyncMock, return_value=proc):
        result = await generate_image("eco sneakers")
    assert result == "https://img.test/x.png"


@pytest.mark.asyncio
async def test_returns_none_on_node_error():
    """Returns None when Node outputs an error JSON."""
    proc = _make_proc(stdout=b'{"error":"generation failed"}')
    with patch("asyncio.create_subprocess_exec", new_callable=AsyncMock, return_value=proc):
        result = await generate_image("eco sneakers")
    assert result is None


@pytest.mark.asyncio
async def test_returns_none_on_timeout():
    """Returns None (not raises) when the subprocess exceeds the hard timeout."""

    async def slow_proc(*args, **kwargs):
        proc = MagicMock()
        async def _slow_communicate():
            await asyncio.sleep(70)  # exceeds 60-second timeout
            return b"", b""
        proc.communicate = _slow_communicate
        return proc

    with patch("asyncio.create_subprocess_exec", new_callable=AsyncMock, side_effect=slow_proc):
        # Override timeout to 0.1s so the test finishes quickly
        with patch("services.image_service._SUBPROCESS_TIMEOUT", 0.1):
            result = await generate_image("eco sneakers")
    assert result is None


@pytest.mark.asyncio
async def test_returns_none_on_invalid_json():
    """Returns None when Node stdout is not valid JSON."""
    proc = _make_proc(stdout=b"not json")
    with patch("asyncio.create_subprocess_exec", new_callable=AsyncMock, return_value=proc):
        result = await generate_image("eco sneakers")
    assert result is None


@pytest.mark.asyncio
async def test_returns_none_on_missing_key():
    """Returns None when Node stdout JSON lacks the 'image_url' key."""
    proc = _make_proc(stdout=b'{"something":"else"}')
    with patch("asyncio.create_subprocess_exec", new_callable=AsyncMock, return_value=proc):
        result = await generate_image("eco sneakers")
    assert result is None


@pytest.mark.asyncio
async def test_returns_none_on_subprocess_exception():
    """Returns None when asyncio.create_subprocess_exec raises OSError."""
    with patch(
        "asyncio.create_subprocess_exec",
        new_callable=AsyncMock,
        side_effect=OSError("node not found"),
    ):
        result = await generate_image("eco sneakers")
    assert result is None
