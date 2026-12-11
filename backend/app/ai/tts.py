"""Text to speech (BACKEND.md §4). Never blocks the citizen: on any problem it returns None and the
frontend reads the text with the browser's speechSynthesis.

Voices, in order: Azure AI Speech (Algerian voice ar-DZ, if AZURE_SPEECH_KEY is set), then ElevenLabs
(if ELEVENLABS_API_KEY is set), then Gemini TTS (if GEMINI_TTS_MODEL is set), else None -> browser voice.
Audio is cached by hash of (voice, language, text) under STORAGE_DIR/audio/<id>.wav (or .mp3 when streamed).

Streaming (ElevenLabs, fastest): prepare_stream() returns the audio_url at once without generating anything;
the first GET /audio/<id> streams the voice from ElevenLabs to the browser (sound after ~1 s) and caches it.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import logging
import re
import wave
from pathlib import Path

from .azure_speech import AzureSpeech
from .elevenlabs_speech import ElevenLabsSpeech
from .errors import AiModuleError
from .gemini_client import GeminiClient

log = logging.getLogger("sahla.ai")
MAX_TTS_CHARS = 1500
_AUDIO_ID = re.compile(r"^[0-9a-f]{32}$")


def audio_id_for(text: str, language: str, voice: str = "") -> str:
    return hashlib.sha256(f"{voice}\n{language}\n{text}".encode("utf-8")).hexdigest()[:32]


def synthesize(
    text: str,
    language: str,
    client: GeminiClient | None,
    storage_dir: Path,
    *,
    azure: AzureSpeech | None = None,
    elevenlabs: ElevenLabsSpeech | None = None,
) -> str | None:
    """Returns the contract's audio_url ("/audio/<id>") or None (-> browser speechSynthesis). Never raises."""
    text = (text or "").strip()
    if not text or len(text) > MAX_TTS_CHARS:
        return None
    for name, provider in (("azure", azure), ("elevenlabs", elevenlabs)):
        if provider is not None:
            url = _cached_or_make(text, language, f"{name}:{provider.voice_for(language)}", storage_dir,
                                  lambda p=provider: p.speak(text, language))
            if url:
                return url
    if client is not None and client.tts_model:
        return _cached_or_make(text, language, f"gemini:{client.tts_model}:{client.tts_voice}", storage_dir,
                               lambda: _gemini_wav(client, text))
    return None


def _cached_or_make(text: str, language: str, voice: str, storage_dir: Path, make) -> str | None:
    audio_id = audio_id_for(text, language, voice)
    path = Path(storage_dir) / "audio" / f"{audio_id}.wav"
    if not path.exists():
        try:
            data = make()
        except AiModuleError as exc:
            log.warning("TTS %s failed: %s", voice, exc)
            return None
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return f"/audio/{audio_id}"


def _gemini_wav(client: GeminiClient, text: str) -> bytes:
    data, mime = client.generate_speech(text)
    return data if mime.startswith("audio/wav") else pcm_to_wav(data, _rate(mime))


def audio_path(audio_id: str, storage_dir: Path) -> Path | None:
    """For GET /audio/{audio_id}: the cached file (.wav or .mp3), or None. Rejects anything but our ids."""
    if not _AUDIO_ID.match(audio_id or ""):
        return None
    for ext in ("wav", "mp3"):
        path = Path(storage_dir) / "audio" / f"{audio_id}.{ext}"
        if path.exists():
            return path
    return None


def pcm_from_cache(audio_id: str, storage_dir: Path) -> bytes | None:
    """Raw PCM of a cached .wav (for the Web Audio player), or None."""
    path = audio_path(audio_id, storage_dir)
    if path is None or path.suffix != ".wav":
        return None
    with wave.open(str(path), "rb") as w:
        return w.readframes(w.getnframes())


def media_type(path: Path) -> str:
    return "audio/mpeg" if path.suffix == ".mp3" else "audio/wav"


# ---- streaming (ElevenLabs) ----------------------------------------------------------
def prepare_stream(text: str, language: str, storage_dir: Path, elevenlabs: ElevenLabsSpeech | None) -> str | None:
    """audio_url at once (nothing generated yet), or None when streaming is not possible. Never raises."""
    text = (text or "").strip()
    if elevenlabs is None or not text or len(text) > MAX_TTS_CHARS:
        return None
    audio_id = audio_id_for(text, language, f"elevenlabs-stream:{elevenlabs.voice_for(language)}")
    folder = Path(storage_dir) / "audio"
    if not any((folder / f"{audio_id}.{ext}").exists() for ext in ("mp3", "wav")):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{audio_id}.pending.json").write_text(json.dumps({"text": text, "language": language}), encoding="utf-8")
    return f"/audio/{audio_id}"


def open_pending_stream(audio_id: str, storage_dir: Path, elevenlabs: ElevenLabsSpeech | None, *, pcm: bool = False):
    """For GET /audio/{id} when no file is cached: an iterator of audio chunks that also writes the cache,
    or None (-> 404). Raises AiModuleError if ElevenLabs refuses before the first byte (-> 502, browser voice).
    pcm=False: MP3 (for an <audio> element, cached as .mp3). pcm=True: raw 16-bit 24 kHz mono PCM, for pages
    that play pieces as they arrive with Web Audio (Safari buffers a whole MP3 stream first); cached as .wav."""
    if elevenlabs is None or not _AUDIO_ID.match(audio_id or ""):
        return None
    folder = Path(storage_dir) / "audio"
    pending = folder / f"{audio_id}.pending.json"
    if not pending.exists():
        return None
    job = json.loads(pending.read_text(encoding="utf-8"))
    chunks = elevenlabs.open_stream(job["text"], job["language"], pcm=pcm)
    final = folder / f"{audio_id}.{'wav' if pcm else 'mp3'}"

    def stream_and_cache():
        tmp = folder / f"{audio_id}.{os.getpid()}.part"
        complete = False
        try:
            with tmp.open("wb") as out:
                for chunk in chunks:
                    out.write(chunk)
                    yield chunk
            complete = True
        except Exception as exc:  # noqa: BLE001 - the browser falls back to its own voice on a broken stream
            log.warning("ElevenLabs stream broke: %s", exc)
        finally:
            if complete and tmp.stat().st_size > 0:
                if pcm:
                    final.write_bytes(pcm_to_wav(tmp.read_bytes(), 24000))
                    tmp.unlink(missing_ok=True)
                else:
                    tmp.replace(final)
                pending.unlink(missing_ok=True)
            else:
                tmp.unlink(missing_ok=True)
    return stream_and_cache()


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
