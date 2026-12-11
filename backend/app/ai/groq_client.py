"""Groq: last backup when every Gemini model fails (overloaded, out of quota). Fast and with higher free limits.

- chat_json: same contract as GeminiClient.generate_json (system prompt + text -> validated Pydantic model).
- transcribe: Whisper speech-to-text, so a voice question still works when Gemini is down.
Plain REST calls (OpenAI-compatible API), no extra dependency. Configure with GROQ_API_KEY (+ GROQ_MODEL).
"""
from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request
import uuid
from typing import Callable, TypeVar

from pydantic import BaseModel, ValidationError

from . import errors

T = TypeVar("T", bound=BaseModel)
API = "https://api.groq.com/openai/v1"
# Tried in order: each model has its own free limit (8,000 tokens/minute, 1,000 requests/day), so a 429 on one
# moves to the next. Measured 11 Dec on our Darija questions: gpt-oss-120b ~1.2-2.4 s (best), gpt-oss-20b OK,
# qwen3.8-27b once answered a Darija question in French.
DEFAULT_MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]  # qwen last: weaker in Darija
DEFAULT_TRANSCRIBE_MODEL = "whisper-large-v3"
MAX_WAIT_PER_MODEL_S = 10  # a slow Groq model is abandoned for the next one


def _reasoning(model: str) -> dict:
    """Reasoning models think before answering: keep it short (gpt-oss: 7.3 s by default, 1.2-2 s with "low")."""
    if "gpt-oss" in model:
        return {"reasoning_effort": "low"}
    if "qwen3" in model:
        return {"reasoning_effort": "none"}
    return {}


class GroqClient:
    def __init__(
        self,
        api_key: str,
        *,
        model: str | list[str] | None = None,
        transcribe_model: str | None = None,
        opener: Callable = urllib.request.urlopen,
    ):
        # Several keys (comma-separated, from different Groq accounts) multiply the free daily limit:
        # each model is tried with every key before moving to the next (weaker) model.
        self.api_keys = [k.strip() for k in api_key.split(",") if k.strip()]
        self.api_key = self.api_keys[0]
        if isinstance(model, str):
            model = [m.strip() for m in model.split(",") if m.strip()]
        self.models = list(model or DEFAULT_MODELS)
        self.model = self.models[0]  # the model that answered last (shown on the test page)
        self.transcribe_model = transcribe_model or DEFAULT_TRANSCRIBE_MODEL
        self._open = opener

    # ---- structured JSON answer -------------------------------------------------
    def chat_json(self, *, system: str, text: str, output_model: type[T], timeout_s: float, temperature: float = 0.2) -> T:
        schema = json.dumps(output_model.model_json_schema(), ensure_ascii=False, separators=(",", ":"))
        messages = [
            {"role": "system", "content": system + "\n\nReturn ONLY a JSON object matching this JSON schema:\n" + schema},
            {"role": "user", "content": text},
        ]
        attempts = [(model, key) for model in self.models for key in self.api_keys]
        for i, (model, key) in enumerate(attempts):
            body = {"model": model, "temperature": temperature, "messages": messages,
                    "response_format": {"type": "json_object"}, **_reasoning(model)}
            try:
                result = self._chat_once(body, output_model, min(timeout_s, MAX_WAIT_PER_MODEL_S), key)
                self.model = model
                return result
            except errors.AiModuleError as exc:
                if exc.code not in ("rate_limited", "ai_timeout", "ai_invalid_response") or i == len(attempts) - 1:
                    raise
        raise AssertionError("unreachable")

    def _chat_once(self, body: dict, output_model: type[T], timeout_s: float, key: str | None = None) -> T:
        last_error = ""
        for attempt in (1, 2):
            try:
                data = self._post_json("/chat/completions", body, timeout_s, key)
            except errors.AiModuleError as exc:
                if exc.code != "ai_invalid_response" or attempt == 2:
                    raise
                last_error = exc.detail
                continue
            try:
                content = data["choices"][0]["message"]["content"]
                return output_model.model_validate_json(content)
            except (KeyError, IndexError, TypeError, ValidationError) as exc:
                last_error = str(exc)[:300]
        raise errors.ai_invalid_response(f"Groq: {last_error}")

    # ---- speech to text ---------------------------------------------------------
    def transcribe(self, audio: bytes, mime_type: str, *, timeout_s: float) -> str:
        ext = {"audio/webm": "webm", "audio/ogg": "ogg", "audio/mp4": "m4a", "audio/mpeg": "mp3"}.get(mime_type, "wav")
        boundary = uuid.uuid4().hex
        fields = {"model": self.transcribe_model, "language": "ar", "response_format": "json", "temperature": "0"}
        parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items()]
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="question.{ext}"\r\n'
            f"Content-Type: {mime_type or 'audio/wav'}\r\n\r\n".encode() + audio + b"\r\n"
        )
        payload = b"".join(parts) + f"--{boundary}--\r\n".encode()
        for i, key in enumerate(self.api_keys):
            try:
                data = self._post("/audio/transcriptions", payload, f"multipart/form-data; boundary={boundary}", timeout_s, key)
                break
            except errors.AiModuleError as exc:
                if exc.code != "rate_limited" or i == len(self.api_keys) - 1:
                    raise
        text = (data.get("text") or "").strip()
        if not text:
            raise errors.ai_invalid_response("Groq: empty transcript")
        return text

    # ---- transport --------------------------------------------------------------
    def _post_json(self, path: str, body: dict, timeout_s: float, key: str | None = None) -> dict:
        return self._post(path, json.dumps(body).encode("utf-8"), "application/json", timeout_s, key)

    def _post(self, path: str, payload: bytes, content_type: str, timeout_s: float, key: str | None = None) -> dict:
        request = urllib.request.Request(
            API + path, data=payload, method="POST",
            headers={"Authorization": f"Bearer {key or self.api_key}", "Content-Type": content_type, "User-Agent": "sahla-backend"},
        )
        try:
            with self._open(request, timeout=timeout_s) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as exc:
            detail = f"Groq HTTP {exc.code}: {_error_text(exc)}"
            if exc.code == 429:
                raise errors.rate_limited(detail) from exc
            if exc.code == 400 and ("json_validate_failed" in detail or "Failed to validate JSON" in detail):
                raise errors.ai_invalid_response(detail) from exc  # the model wrote bad JSON: retry / next model
            raise errors.ai_unavailable(detail, retryable=exc.code >= 500) from exc
        except (TimeoutError, socket.timeout) as exc:
            raise errors.ai_timeout("Groq timeout") from exc
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, (TimeoutError, socket.timeout)):
                raise errors.ai_timeout("Groq timeout") from exc
            raise errors.ai_unavailable(f"Groq unreachable: {exc.reason}") from exc
        except json.JSONDecodeError as exc:
            raise errors.ai_invalid_response("Groq: response is not JSON") from exc


def _error_text(exc: urllib.error.HTTPError) -> str:
    try:
        return exc.read().decode("utf-8", "replace")[:200]
    except Exception:  # noqa: BLE001 - only for the log message
        return ""
