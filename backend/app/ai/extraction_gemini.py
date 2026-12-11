"""Gemini call used by document extraction.

INTEGRATION POINT: BACKEND.md says every Gemini call goes through `app/ai/gemini_client.py`
(owned by Person 2, Hana). That file is not on `main` yet. Until it is merged, this module makes
the call with the same rules (40 s timeout for documents, one retry with backoff on 429/5xx,
structured JSON output). When Hana's client is available, replace the body of `generate_json`
with a call to her client. Nothing else in the extraction code needs to change.
"""

from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass

DOCUMENT_TIMEOUT_S = 40.0
RETRY_BACKOFF_S = 2.0


class ExtractionUnavailableError(RuntimeError):
    """Gemini cannot be called (no API key, no model name, SDK missing)."""


@dataclass(frozen=True)
class FilePart:
    data: bytes
    mime_type: str


def model_name() -> str:
    return os.getenv("GEMINI_MODEL", "").strip()


def _is_retryable(error: Exception) -> bool:
    code = getattr(error, "code", None)
    return isinstance(code, int) and (code == 429 or 500 <= code < 600)


async def generate_json(
    prompt: str,
    parts: list[FilePart],
    response_schema: dict,
    timeout_s: float = DOCUMENT_TIMEOUT_S,
) -> str:
    """Send the prompt and the files in ONE Gemini call and return the raw JSON text."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = model_name()
    if not api_key:
        raise ExtractionUnavailableError("GEMINI_API_KEY is not set")
    if not model:
        raise ExtractionUnavailableError("GEMINI_MODEL is not set")
    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:  # pragma: no cover - dependency is in requirements.txt
        raise ExtractionUnavailableError("google-genai is not installed") from exc

    client = genai.Client(api_key=api_key)
    contents = [types.Part.from_bytes(data=part.data, mime_type=part.mime_type) for part in parts]
    contents.append(prompt)
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_json_schema=response_schema,
        temperature=0,
    )

    for attempt in range(2):
        try:
            response = await asyncio.wait_for(
                client.aio.models.generate_content(model=model, contents=contents, config=config),
                timeout=timeout_s,
            )
            return response.text or ""
        except asyncio.TimeoutError as exc:
            raise TimeoutError(f"Gemini did not answer within {timeout_s:.0f} s") from exc
        except Exception as exc:
            if attempt == 0 and _is_retryable(exc):
                await asyncio.sleep(RETRY_BACKOFF_S)
                continue
            raise
    raise RuntimeError("unreachable")  # pragma: no cover
