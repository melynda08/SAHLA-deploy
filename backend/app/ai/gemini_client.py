"""The single place that calls Gemini (BACKEND.md §4).

- Timeouts: documents 40 s, audio 30 s, text 20 s (caller passes timeout_s): the TOTAL wait, fallback included.
- With fallback models: the main model gets 40 % of the time; if it is slow (timeout, 504), overloaded
  (5xx, 429) or out of quota, the next fallback model is tried at once, sharing the time left. No same-model retry.
- Without a fallback: one retry with backoff on 429 / 5xx. Timeouts and 504 are never retried.
- Groq (optional). With text_first="groq" (AI_TEXT_FIRST, default when GROQ_API_KEY is set), text-only requests
  (typed questions, translations) go to Groq first and Gemini is their backup; audio always goes to Gemini first.
- Otherwise Groq is the last backup. When every Gemini model fails, text requests go to Groq, and for the next
  GEMINI_DOWN_S seconds they go straight to Groq (no more waiting on an overloaded Gemini).
- Structured output: the model must return JSON matching a Pydantic model.
  Invalid JSON -> one retry -> ai_invalid_response (502, retryable).
"""
from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path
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
MAIN_MODEL_SHARE = 0.4  # share of timeout_s given to the main model when fallbacks exist
DAILY_QUOTA_SKIP_S = 3600  # skip time for a model out of daily quota when Google gives no retryDelay
GEMINI_DOWN_S = 300  # after a full Gemini failure, skip Gemini for this long when a backup exists
MIN_DEADLINE_S = 10  # Gemini rejects a deadline under 10 s (400 INVALID_ARGUMENT)


class GeminiClient:
    def __init__(
        self,
        api_key: str,
        model: str,
        *,
        thinking_level: str | None = None,
        tts_model: str | None = None,
        tts_voice: str = "Kore",
        fallback_model: str | list[str] | None = None,
        backup: Any = None,
        quota_file: Path | None = None,
        text_first: str = "gemini",
        sdk_client: Any = None,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.model = model
        self.thinking_level = thinking_level
        self.tts_model = tts_model
        self.tts_voice = tts_voice
        if isinstance(fallback_model, str):
            fallback_model = [m.strip() for m in fallback_model.split(",")]
        self.fallback_models = [m for m in dict.fromkeys(fallback_model or []) if m and m != model]
        self.backup = backup  # GroqClient or None
        self.text_first = text_first if backup else "gemini"  # "groq": text-only requests go to Groq first
        self._gemini_down_until = 0.0
        # model -> wall-clock time until which it is skipped (out of daily quota); saved so a restart remembers it
        self._quota_file = Path(quota_file) if quota_file else None
        self._exhausted_until: dict[str, float] = self._load_quota()
        self.last_model: str | None = None  # model that produced the last response (shown on the test page)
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
            thinking_config=types.ThinkingConfig(thinking_level=self.thinking_level) if self.thinking_level else None,
        )
        text_only = all(isinstance(c, str) for c in contents)
        if self.backup and text_only and self.text_first == "groq":
            try:
                return self._backup_json(contents, output_model, system, timeout_s, temperature)
            except errors.AiModuleError as exc:
                if not exc.retryable:
                    raise
                log.warning("Groq failed (%s), using Gemini", exc.code)
                return self._gemini_json(contents, output_model, config, timeout_s)
        if self.backup and text_only and self.gemini_down():
            return self._backup_json(contents, output_model, system, timeout_s, temperature)
        try:
            return self._gemini_json(contents, output_model, config, timeout_s)
        except errors.AiModuleError as exc:
            if not (self.backup and exc.retryable):
                raise
            self._gemini_down_until = time.monotonic() + GEMINI_DOWN_S
            if not text_only:  # audio: the caller transcribes with the backup (assistant.ask_audio)
                raise
            log.warning("all Gemini models failed (%s), using Groq", exc.code)
            return self._backup_json(contents, output_model, system, timeout_s, temperature)

    def gemini_down(self) -> bool:
        """True right after every Gemini model failed (only tracked when a backup exists)."""
        return time.monotonic() < self._gemini_down_until

    def _gemini_json(self, contents: list, output_model: type[T], config, timeout_s: float) -> T:
        last_error = ""
        for attempt in (1, 2):
            response = self._call(self.model, contents, config, timeout_s)
            text = getattr(response, "text", None) or ""
            try:
                return output_model.model_validate_json(text)
            except ValidationError as exc:
                last_error = str(exc)[:300]
                log.warning("Gemini returned invalid JSON (attempt %s): %s", attempt, last_error)
        raise errors.ai_invalid_response(last_error)

    def _backup_json(self, contents: list, output_model: type[T], system: str, timeout_s: float, temperature: float) -> T:
        result = self.backup.chat_json(system=system, text="\n\n".join(contents), output_model=output_model,
                                       timeout_s=timeout_s, temperature=temperature)
        self.last_model = f"groq {self.backup.model}"
        return result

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
        )
        response = self._call(self.tts_model, [text], config, timeout_s)
        try:
            part = response.candidates[0].content.parts[0]
            return part.inline_data.data, part.inline_data.mime_type or "audio/L16;rate=24000"
        except (AttributeError, IndexError, TypeError) as exc:
            raise errors.ai_invalid_response(f"no audio in TTS response: {exc}") from exc

    # ---- transport: fallback model, errors, retry --------------------------------
    def _call(self, model: str, contents: list, config: types.GenerateContentConfig, timeout_s: float):
        chain = [model, *self.fallback_models] if model == self.model else [model]
        now = time.time()
        chain = [m for m in chain if self._exhausted_until.get(m, 0) <= now] or chain  # skip models out of quota
        if len(chain) == 1:
            return self._attempt(chain[0], contents, config, timeout_s, retry=True)
        start = time.monotonic()
        for i, current in enumerate(chain):
            left = timeout_s - (time.monotonic() - start)
            budget = max(timeout_s * MAIN_MODEL_SHARE if i == 0 else left / (len(chain) - i), MIN_DEADLINE_S)
            try:  # fallbacks get one quick retry on 503 (they are often briefly overloaded); the main model does not
                return self._attempt(current, contents, config, budget, retry=i > 0)
            except errors.AiModuleError as exc:
                last_model = i == len(chain) - 1
                if not exc.retryable or last_model:  # 400: the next model would fail the same way
                    raise
                log.warning("%s on %s, switching to %s", exc.code, current, chain[i + 1])
        raise AssertionError("unreachable")

    def _mark_exhausted(self, model: str, error_text: str) -> None:
        delay = re.search(r"retryDelay'?\"?:\s*'?\"?(\d+)s", error_text)  # Google says when the quota resets
        self._exhausted_until[model] = time.time() + (int(delay.group(1)) if delay else DAILY_QUOTA_SKIP_S)
        log.warning("%s is out of daily quota until %s", model, time.strftime("%H:%M", time.localtime(self._exhausted_until[model])))
        if self._quota_file:
            try:
                self._quota_file.parent.mkdir(parents=True, exist_ok=True)
                self._quota_file.write_text(json.dumps(self._exhausted_until))
            except OSError as exc:
                log.warning("cannot save quota state: %s", exc)

    def _load_quota(self) -> dict[str, float]:
        try:
            data = json.loads(self._quota_file.read_text()) if self._quota_file and self._quota_file.exists() else {}
        except (OSError, ValueError):
            return {}
        now = time.time()
        return {m: float(t) for m, t in data.items() if float(t) > now}

    def _attempt(self, model: str, contents: list, config: types.GenerateContentConfig, timeout_s: float, *, retry: bool):
        timeout_ms = int(max(timeout_s, MIN_DEADLINE_S) * 1000)
        config = config.model_copy(update={"http_options": types.HttpOptions(timeout=timeout_ms)})
        for attempt in (1, 2):
            try:
                response = self._sdk.models.generate_content(model=model, contents=contents, config=config)
                self.last_model = model
                return response
            except genai_errors.APIError as exc:
                code = exc.code or 0
                if code == 504:  # DEADLINE_EXCEEDED: the model was too slow, waiting again would double it
                    raise errors.ai_timeout(str(exc)[:300]) from exc
                transient = code == 429 or code >= 500
                daily_quota = code == 429 and "PerDay" in str(exc)  # waiting 1.5 s will not help
                if daily_quota:
                    self._mark_exhausted(model, str(exc))
                if retry and transient and not daily_quota and attempt == 1:
                    log.warning("Gemini %s on %s, retrying once", code, model)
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
