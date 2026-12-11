"""Cached speech synthesis. Audio is stored privately and served only by an API route."""

import hashlib
import io
import wave
from pathlib import Path

from app.ai.gemini_client import generate_audio_bytes
from app.config import STORAGE_DIR


def audio_path(audio_id: str) -> Path:
    return STORAGE_DIR / "audio" / f"{audio_id}.wav"


def recorded_audio_path(audio_id: str) -> Path:
    from app.config import BACKEND_DIR

    return BACKEND_DIR / "data" / "demo" / "audio" / f"{audio_id}.wav"


async def synthesize(text: str, language: str) -> str | None:
    from app.config import GEMINI_TTS_MODEL

    if not GEMINI_TTS_MODEL:
        return None
    audio_id = hashlib.sha256(f"{language}\0{text}".encode()).hexdigest()[:24]
    target = audio_path(audio_id)
    if target.is_file():
        return f"/api/v1/audio/{audio_id}"
    pcm = await generate_audio_bytes(text=text, language=language)
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    target.parent.chmod(0o700)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(24000)
        wav_file.writeframes(pcm)
    target.write_bytes(buffer.getvalue())
    target.chmod(0o600)
    return f"/api/v1/audio/{audio_id}"
