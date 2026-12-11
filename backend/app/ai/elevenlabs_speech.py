"""ElevenLabs text-to-speech: natural multilingual voices (Arabic script read with an Arabic accent).

Used by tts.synthesize() when Azure is not configured. Plain REST call (no extra dependency).
Asks for raw 24 kHz PCM and wraps it in a WAV, so the cache and GET /audio stay WAV-only.
Configure with ELEVENLABS_API_KEY (+ optional ELEVENLABS_VOICE_ID, ELEVENLABS_MODEL).
"""
from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request
from typing import Callable

from . import errors

DEFAULT_VOICE_ID = "CwhRBWXzGAHq8TQ4Fs17"  # "Roger", premade voice chosen by the team; ELEVENLABS_VOICE_ID
DEFAULT_MODEL = "eleven_v4"  # tested 11 Dec on the free plan: 2.1 s, Arabic OK; ELEVENLABS_MODEL
PCM_RATE = 24000
STREAM_FORMAT = "mp3_44100_128"  # streamed: the browser starts playing after ~1 s instead of waiting for the whole file
TIMEOUT_S = 15


class ElevenLabsSpeech:
    def __init__(
        self,
        api_key: str,
        *,
        voice_id: str | None = None,
        model: str | None = None,
        timeout_s: float = TIMEOUT_S,
        opener: Callable = urllib.request.urlopen,
    ):
        self.api_key = api_key
        self.voice_id = voice_id or DEFAULT_VOICE_ID
        self.model = model or DEFAULT_MODEL
        self.timeout_s = timeout_s
        self._open = opener

    def voice_for(self, language: str) -> str:
        return f"{self.model}/{self.voice_id}"

    def open_stream(self, text: str, language: str, *, pcm: bool = False):
        """Starts a streamed MP3 generation; returns an iterator of byte chunks. Errors before the first byte
        raise AiModuleError (so the caller can answer 502 and the page uses the browser voice)."""
        fmt = f"pcm_{PCM_RATE}" if pcm else STREAM_FORMAT
        response = self._request(f"/stream?output_format={fmt}", text, language)

        def chunks():
            with response:
                while chunk := response.read(4096):
                    yield chunk
        return chunks()

    def speak(self, text: str, language: str) -> bytes:
        """WAV bytes. Raises AiModuleError (the caller falls back to the next voice)."""
        from .tts import pcm_to_wav  # local import: tts imports this module

        try:
            with self._request(f"?output_format=pcm_{PCM_RATE}", text, language) as response:
                pcm = response.read()
        except (TimeoutError, socket.timeout) as exc:  # timeout while reading the body
            raise errors.ai_timeout("ElevenLabs timeout") from exc
        if len(pcm) < 100 or pcm[:1] in (b"{", b"<"):
            raise errors.ai_invalid_response("ElevenLabs did not return audio")
        return pcm_to_wav(pcm, PCM_RATE)

    def _request(self, suffix: str, text: str, language: str):
        body = {"text": text, "model_id": self.model}
        if language in ("ar", "darija"):
            body["language_code"] = "ar"
        elif language == "fr":
            body["language_code"] = "fr"
        request = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}{suffix}",
            data=json.dumps(body).encode("utf-8"),
            method="POST",
            headers={"xi-api-key": self.api_key, "Content-Type": "application/json", "User-Agent": "sahla-backend"},
        )
        try:
            return self._open(request, timeout=self.timeout_s)
        except urllib.error.HTTPError as exc:
            detail = f"ElevenLabs HTTP {exc.code}: {_error_text(exc)}"
            if exc.code == 429:
                raise errors.rate_limited(detail) from exc
            raise errors.ai_unavailable(detail, retryable=exc.code >= 500) from exc
        except (TimeoutError, socket.timeout) as exc:
            raise errors.ai_timeout("ElevenLabs timeout") from exc
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, (TimeoutError, socket.timeout)):
                raise errors.ai_timeout("ElevenLabs timeout") from exc
            raise errors.ai_unavailable(f"ElevenLabs unreachable: {exc.reason}") from exc


def _error_text(exc: urllib.error.HTTPError) -> str:
    try:
        return exc.read().decode("utf-8", "replace")[:200]
    except Exception:  # noqa: BLE001 - only for the log message
        return ""
