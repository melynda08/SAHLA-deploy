"""The single place that calls Gemini (BACKEND.md §4).

- Timeouts: documents 40 s, audio 30 s, text 20 s (caller passes timeout_s).
- One retry with backoff on 429 / 5xx. Timeouts are not retried (they would double the wait).
- Structured output: the model must return JSON matching a Pydantic model.
  Invalid JSON -> one retry -> ai_invalid_response (502, retryable).
"""
from __future__ import annotations

import logging
import time
from typing import Any, Callable, TypeVar

from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel, ValidationError

from . import errors

log = logging.getLogger("sahla.ai")


def _http_errors() -> tuple[tuple, tuple]:
    """(timeout classes, other HTTP error classes) for whichever httpx flavour the SDK uses."""
    timeouts, others = [TimeoutError], []
    for name in ("httpx", "httpx2"):
        try:
            mod = __import__(name)
        except ImportError:
            continue
        timeouts.append(mod.TimeoutException)
        others.append(mod.HTTPError)
    return tuple(timeouts), tuple(others)


_TIMEOUT_ERRORS, _HTTP_ERRORS = _http_errors()
T = TypeVar("T", bound=BaseModel)

TIMEOUT_TEXT_S = 20
TIMEOUT_AUDIO_S = 30
TIMEOUT_DOCUMENT_S = 40
RETRY_BACKOFF_S = 1.5


class GeminiClient:
    def __init__(
        self,
        api_key: str,
        model: str,
        *,
        thinking_level: str | None = None,
        tts_model: str | None = None,
        tts_voice: str = "Kore",
        fallback_model: str | None = None,
        sdk_client: Any = None,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.model = model
        self.thinking_level = thinking_level
        self.tts_model = tts_model
        self.tts_voice = tts_voice
        self.fallback_model = fallback_model if fallback_model and fallback_model != model else None
        self._sdk = sdk_client or genai.Client(api_key=api_key)
        self._sleep = sleep

    # ---- structured JSON output -------------------------------------------------
    def generate_json(
        self,
        *,
        contents: list,
        output_model: type[T],
        system: str,
        timeout_s: float,
        temperature: float = 0.2,
    ) -> T:
        config = types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            response_schema=output_model,
            temperature=temperature,
            http_options=types.HttpOptions(timeout=int(timeout_s * 1000)),
            thinking_config=types.ThinkingConfig(thinking_level=self.thinking_level) if self.thinking_level else None,
        )
        last_error = ""
        for attempt in (1, 2):
            response = self._call(self.model, contents, config)
            text = getattr(response, "text", None) or ""
            try:
                return output_model.model_validate_json(text)
            except ValidationError as exc:
                last_error = str(exc)[:300]
                log.warning("Gemini returned invalid JSON (attempt %s): %s", attempt, last_error)
        raise errors.ai_invalid_response(last_error)

    # ---- text to speech ---------------------------------------------------------
    def generate_speech(self, text: str, *, timeout_s: float = TIMEOUT_TEXT_S) -> tuple[bytes, str]:
        """Returns (audio bytes, mime type). Gemini TTS returns raw PCM (audio/L16;rate=24000)."""
        if not self.tts_model:
            raise errors.ai_unavailable("no TTS model configured", retryable=False)
        config = types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=self.tts_voice)
                )
            ),
            http_options=types.HttpOptions(timeout=int(timeout_s * 1000)),
        )
        response = self._call(self.tts_model, [text], config)
        try:
            part = response.candidates[0].content.parts[0]
            return part.inline_data.data, part.inline_data.mime_type or "audio/L16;rate=24000"
        except (AttributeError, IndexError, TypeError) as exc:
            raise errors.ai_invalid_response(f"no audio in TTS response: {exc}") from exc

    # ---- transport: errors and one retry ----------------------------------------
    def _call(self, model: str, contents: list, config: types.GenerateContentConfig):
        for attempt in (1, 2):
            try:
                return self._sdk.models.generate_content(model=model, contents=contents, config=config)
            except genai_errors.APIError as exc:
                code = exc.code or 0
                transient = code == 429 or code >= 500
                daily_quota = code == 429 and "PerDay" in str(exc)  # waiting 1.5 s will not help
                if self.fallback_model and model == self.model and (daily_quota or (transient and attempt == 2)):
                    log.warning("Gemini %s on %s, switching to %s", code, model, self.fallback_model)
                    return self._call(self.fallback_model, contents, config)
                if transient and attempt == 1 and not daily_quota:
                    log.warning("Gemini %s, retrying once", code)
                    self._sleep(RETRY_BACKOFF_S)
                    continue
                if code == 429:
                    raise errors.rate_limited(str(exc)[:300]) from exc
                raise errors.ai_unavailable(str(exc)[:300], retryable=transient) from exc
            except _TIMEOUT_ERRORS as exc:
                raise errors.ai_timeout(str(exc)[:300]) from exc
            except _HTTP_ERRORS as exc:  # network down, DNS, connection reset
                raise errors.ai_unavailable(str(exc)[:300]) from exc
        raise AssertionError("unreachable")
