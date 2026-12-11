"""Glue between the API routes (Person 1) and the AI modules.

- Henna (Person 2): app/ai/ — assistant, voice, translation, TTS, Gemini client.
- Imene (Person 3): app/ai/extract_document.py — document reading.

The routes never build a Gemini client themselves: they ask this module.
"""

from __future__ import annotations

from functools import lru_cache

import app.config  # noqa: F401  (loads .env and normalizes GEMINI_API_KEY / GEMINI_MODEL first)
from app.ai import AiSettings, load_catalog, make_client
from app.ai.extract_document import ExtractionProvider
from app.ai.gemini_client import GeminiClient
from app.config import PROCEDURES_DIR


@lru_cache(maxsize=1)
def ai_settings() -> AiSettings:
    return AiSettings.from_env()


@lru_cache(maxsize=1)
def gemini_client() -> GeminiClient | None:
    """Henna's client, or None in demo mode (no API key or DEMO_MODE=true)."""
    return make_client(ai_settings())


def catalog() -> list[dict]:
    """The procedures catalog: the ONLY knowledge the assistant may use. Re-read on each call
    (a few small JSON files), so Person 6's verified files are picked up without a restart."""
    return load_catalog(PROCEDURES_DIR)


@lru_cache(maxsize=1)
def extraction_provider() -> ExtractionProvider:
    """Imene's live document reading. Demo documents never reach it: the analyze route replays
    their recorded extraction by ID."""
    return ExtractionProvider()
