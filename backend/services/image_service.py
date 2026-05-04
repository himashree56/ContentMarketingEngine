"""
services/image_service.py — Image generation via Pollinations.ai.

Contract:
  - Always returns ``str | None`` — NEVER raises.
  - Returns the image URL on success, ``None`` on any failure.
"""
from __future__ import annotations

import logging
import urllib.parse
import random

logger = logging.getLogger(__name__)

async def generate_image(prompt: str) -> str | None:
    """Generate an image via Pollinations.ai (Free, Fast, Reliable).
    
    Returns a URL string or None on failure.
    """
    try:
        logger.info("Generating image via Pollinations.ai for prompt: %s", prompt[:50])
        
        # Clean and encode the prompt
        clean_prompt = prompt.strip().replace("\n", " ")
        encoded_prompt = urllib.parse.quote(clean_prompt)
        
        # Add a random seed to ensure a unique image every time
        seed = random.randint(0, 99999999)
        
        # Build the URL (Flux model is high quality)
        image_url = f"https://pollinations.ai/p/{encoded_prompt}?width=1024&height=1024&seed={seed}&model=flux"
        
        return image_url
        
    except Exception as exc:  # noqa: BLE001
        logger.error("Image generation failed: %s", exc)
        return None
