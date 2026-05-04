"""
config.py — Application settings loaded from .env via python-dotenv.

A single `settings` instance is imported everywhere in the backend.
"""
from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Centralised configuration object.

    Reads from environment variables (populated by python-dotenv from .env).
    Raises ``ValueError`` immediately at import time if a required variable is
    absent so the developer gets clear feedback rather than a cryptic runtime
    error later.
    """

    def __init__(self) -> None:
        self.LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "ollama").lower()
        self.OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "mistral")
        self.OPENROUTER_MODEL: str = os.getenv("OPENROUTER_MODEL", "google/gemma-2-9b-it:free")
        
        api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        if self.LLM_PROVIDER == "openrouter" and not api_key:
            raise ValueError(
                "OPENROUTER_API_KEY is required when LLM_PROVIDER is 'openrouter'."
            )
        self.OPENROUTER_API_KEY: str = api_key
        self.REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
        model = self.OLLAMA_MODEL if self.LLM_PROVIDER == "ollama" else self.OPENROUTER_MODEL
        print(f"--- LLM CONFIG: Provider={self.LLM_PROVIDER}, Model={model} ---")


# Single shared instance — import this everywhere.
settings = Settings()
