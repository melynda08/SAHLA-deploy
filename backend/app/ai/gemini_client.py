"""Centralized Gemini calls with timeouts, one retry, and schema validation."""

import asyncio
import json
from typing import TypeVar

from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError

from app.config import BACKEND_DIR, GEMINI_API_KEY, GEMINI_MODEL, GEMINI_TTS_MODEL

T = TypeVar("T", bound=BaseModel)


class GeminiUnavailable(RuntimeError):
    """Gemini is not configured or could not complete the request."""


class GeminiTimeout(TimeoutError):
    """Gemini exceeded the request timeout."""


class GeminiInvalidResponse(RuntimeError):
    """Gemini returned data that does not match the requested schema."""


def _status_code(error: Exception) -> int | None:
    code = getattr(error, "status_code", None)
    if code is None:
        code = getattr(error, "code", None)
    if code is None:
        code = getattr(getattr(error, "response", None), "status_code", None)
    try:
        return int(code) if code is not None else None
    except (TypeError, ValueError):
        return None


async def generate_json(
    *,
    prompt: str,
    parts: list[types.Part],
    response_model: type[T],
    timeout_seconds: int,
) -> T:
    if not GEMINI_API_KEY:
        raise GeminiUnavailable("GEMINI_API_KEY is not configured")
    if not GEMINI_MODEL:
        raise GeminiUnavailable("GEMINI_MODEL is not configured")

    client = genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=timeout_seconds * 1000),
    )
    last_error: Exception | None = None
    try:
        for attempt in range(2):
            try:
                response = await asyncio.wait_for(
                    client.aio.models.generate_content(
                        model=GEMINI_MODEL,
                        contents=[prompt, *parts],
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=response_model,
                        ),
                    ),
                    timeout=timeout_seconds,
                )
                try:
                    if not response.text:
                        raise json.JSONDecodeError("Empty response", "", 0)
                    payload = json.loads(response.text)
                    return response_model.model_validate(payload)
                except (json.JSONDecodeError, ValidationError) as exc:
                    last_error = exc
                    if attempt == 0:
                        await asyncio.sleep(0.5)
                        continue
                    raise GeminiInvalidResponse(
                        "Gemini returned invalid structured data"
                    ) from exc
            except TimeoutError as exc:
                raise GeminiTimeout("Gemini request timed out") from exc
            except GeminiInvalidResponse:
                raise
            except Exception as exc:
                last_error = exc
                status = _status_code(exc)
                if attempt == 0 and (
                    status == 429 or (status is not None and 500 <= status <= 599)
                ):
                    await asyncio.sleep(0.5)
                    continue
                raise GeminiUnavailable("Gemini request failed") from exc
        raise GeminiInvalidResponse(
            "Gemini returned invalid structured data"
        ) from last_error
    finally:
        close = getattr(client.aio, "aclose", None)
        if close is not None:
            await close()


async def generate_audio_bytes(
    *, text: str, language: str, timeout_seconds: int = 30
) -> bytes:
    """Generate speech through the centralized Gemini client; return WAV-compatible PCM bytes."""
    if not GEMINI_API_KEY or not GEMINI_TTS_MODEL:
        raise GeminiUnavailable("Gemini TTS is not configured")
    client = genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=timeout_seconds * 1000),
    )
    try:
        for attempt in range(2):
            try:
                tts_template = (
                    BACKEND_DIR / "app" / "ai" / "prompts" / "tts_v1.txt"
                ).read_text(encoding="utf-8")
                response = await asyncio.wait_for(
                    client.aio.models.generate_content(
                        model=GEMINI_TTS_MODEL,
                        contents=tts_template.replace("{language}", language).replace(
                            "{text}", text
                        ),
                        config=types.GenerateContentConfig(
                            response_modalities=["AUDIO"],
                            speech_config=types.SpeechConfig(
                                voice_config=types.VoiceConfig(
                                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                                        voice_name="Kore"
                                    )
                                )
                            ),
                        ),
                    ),
                    timeout=timeout_seconds,
                )
                for candidate in response.candidates or []:
                    for part in candidate.content.parts if candidate.content else []:
                        if part.inline_data and part.inline_data.data:
                            return part.inline_data.data
                if attempt == 0:
                    await asyncio.sleep(0.5)
                    continue
                raise GeminiInvalidResponse("Gemini returned no audio data")
            except TimeoutError as exc:
                raise GeminiTimeout("Gemini TTS request timed out") from exc
            except GeminiInvalidResponse:
                raise
            except Exception as exc:
                status = _status_code(exc)
                if attempt == 0 and (
                    status == 429 or (status is not None and 500 <= status <= 599)
                ):
                    await asyncio.sleep(0.5)
                    continue
                raise GeminiUnavailable("Gemini TTS request failed") from exc
        raise GeminiInvalidResponse("Gemini returned no audio data")
    finally:
        close = getattr(client.aio, "aclose", None)
        if close is not None:
            await close()
