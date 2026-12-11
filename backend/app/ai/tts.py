"""Text to speech (BACKEND.md §4). Never blocks the citizen: on any problem it returns None and the
frontend reads the text with the browser's speechSynthesis.

Audio is cached by hash of (language, text) under STORAGE_DIR/audio/<id>.wav.
"""
from __future__ import annotations

import hashlib
import io
import logging
import re
import wave
from pathlib import Path

from .errors import AiModuleError
from .gemini_client import GeminiClient

log = logging.getLogger("sahla.ai")
MAX_TTS_CHARS = 1500
_AUDIO_ID = re.compile(r"^[0-9a-f]{32}$")


def audio_id_for(text: str, language: str) -> str:
    return hashlib.sha256(f"{language}\n{text}".encode("utf-8")).hexdigest()[:32]


def synthesize(text: str, language: str, client: GeminiClient | None, storage_dir: Path) -> str | None:
    """Returns the contract's audio_url ("/audio/<id>") or None."""
    text = (text or "").strip()
    if not text or len(text) > MAX_TTS_CHARS:
        return None
    audio_id = audio_id_for(text, language)
    path = Path(storage_dir) / "audio" / f"{audio_id}.wav"
    if path.exists():
        return f"/audio/{audio_id}"
    if client is None or not client.tts_model:
        return None
    try:
        data, mime = client.generate_speech(text)
    except AiModuleError as exc:
        log.warning("TTS failed, frontend will use speechSynthesis: %s", exc)
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if mime.startswith("audio/wav") else pcm_to_wav(data, _rate(mime)))
    return f"/audio/{audio_id}"


def audio_path(audio_id: str, storage_dir: Path) -> Path | None:
    """For GET /audio/{audio_id}: the file path, or None (-> 404). Rejects anything but our ids."""
    if not _AUDIO_ID.match(audio_id or ""):
        return None
    path = Path(storage_dir) / "audio" / f"{audio_id}.wav"
    return path if path.exists() else None


def pcm_to_wav(pcm: bytes, rate: int = 24000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)  # 16-bit
        w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()


def _rate(mime: str) -> int:
    m = re.search(r"rate=(\d+)", mime or "")
    return int(m.group(1)) if m else 24000
