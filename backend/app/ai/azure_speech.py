"""Azure AI Speech text-to-speech: Algerian Arabic neural voices (ar-DZ-AminaNeural, ar-DZ-IsmaelNeural).

Used by tts.synthesize() before Gemini TTS. Plain REST call (no extra dependency), returns a WAV file.
Configure with AZURE_SPEECH_KEY and AZURE_SPEECH_REGION (from the Azure portal: Speech resource -> Keys and Endpoint).
"""
from __future__ import annotations

import socket
import urllib.error
import urllib.request
from typing import Callable
from xml.sax.saxutils import escape, quoteattr

from . import errors

DEFAULT_VOICES = {"darija": "ar-DZ-AminaNeural", "ar": "ar-DZ-AminaNeural", "fr": "fr-FR-DeniseNeural"}
OUTPUT_FORMAT = "riff-24khz-16bit-mono-pcm"  # RIFF = a ready-to-play WAV file
TIMEOUT_S = 10


class AzureSpeech:
    def __init__(
        self,
        key: str,
        region: str,
        *,
        voices: dict[str, str] | None = None,
        timeout_s: float = TIMEOUT_S,
        opener: Callable = urllib.request.urlopen,
    ):
        self.key = key
        self.region = region.strip().lower()
        self.voices = {**DEFAULT_VOICES, **(voices or {})}
        self.timeout_s = timeout_s
        self._open = opener

    def voice_for(self, language: str) -> str:
        return self.voices.get(language) or self.voices["ar"]

    def ssml(self, text: str, language: str) -> str:
        voice = self.voice_for(language)
        lang = "-".join(voice.split("-")[:2])  # "ar-DZ-AminaNeural" -> "ar-DZ"
        return (
            f"<speak version='1.0' xml:lang={quoteattr(lang)}>"
            f"<voice name={quoteattr(voice)}>{escape(text)}</voice></speak>"
        )

    def speak(self, text: str, language: str) -> bytes:
        """WAV bytes. Raises AiModuleError (the caller falls back to the browser voice)."""
        request = urllib.request.Request(
            f"https://{self.region}.tts.speech.microsoft.com/cognitiveservices/v1",
            data=self.ssml(text, language).encode("utf-8"),
            method="POST",
            headers={
                "Ocp-Apim-Subscription-Key": self.key,
                "Content-Type": "application/ssml+xml",
                "X-Microsoft-OutputFormat": OUTPUT_FORMAT,
                "User-Agent": "sahla-backend",
            },
        )
        try:
            with self._open(request, timeout=self.timeout_s) as response:
                data = response.read()
        except urllib.error.HTTPError as exc:
            detail = f"Azure TTS HTTP {exc.code}"
            if exc.code == 429:
                raise errors.rate_limited(detail) from exc
            raise errors.ai_unavailable(detail, retryable=exc.code >= 500) from exc
        except (TimeoutError, socket.timeout) as exc:
            raise errors.ai_timeout("Azure TTS timeout") from exc
        except urllib.error.URLError as exc:  # network down, DNS, wrong region
            if isinstance(exc.reason, (TimeoutError, socket.timeout)):
                raise errors.ai_timeout("Azure TTS timeout") from exc
            raise errors.ai_unavailable(f"Azure TTS unreachable: {exc.reason}") from exc
        if not data.startswith(b"RIFF"):
            raise errors.ai_invalid_response("Azure TTS did not return a WAV file")
        return data
