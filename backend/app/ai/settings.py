"""Environment settings for the AI module (see BACKEND.md §3)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_MODEL = "gemini-3.5-flash"  # override with GEMINI_MODEL. Measured 11 Dec: ~1.5 s with thinking "low"; 3.8-flash took 37 s
# GEMINI_FALLBACK_MODEL (comma-separated), tried in order when the main model is slow, overloaded or out of quota.
# Measured 11 Dec: 3.5-flash-lite 0.7 s, 3.6-flash 2.4 s (while 3.5-flash and 3.1-flash-lite hit 504).
DEFAULT_FALLBACK_MODEL = "gemini-3.5-flash-lite,gemini-3.6-flash"
DEFAULT_THINKING_LEVEL = "low"  # GEMINI_THINKING_LEVEL: low / medium / high, empty = model default


def load_dotenv(path: Path) -> None:
    """Minimal .env reader for local scripts (KEY=value lines). Never overrides variables already set."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class AiSettings:
    api_key: str | None
    model: str
    thinking_level: str | None
    tts_model: str | None
    tts_voice: str
    demo_mode: bool
    storage_dir: Path
    demo_dir: Path
    fallback_model: str | None = None
    azure_speech_key: str | None = None
    azure_speech_region: str | None = None
    azure_voices: dict | None = None
    elevenlabs_api_key: str | None = None
    groq_api_key: str | None = None
    groq_model: str | None = None
    text_first: str = "groq"
    elevenlabs_voice_id: str | None = None
    elevenlabs_model: str | None = None

    @classmethod
    def from_env(cls) -> "AiSettings":
        # .env.example currently says GOOGLE_API_KEY, BACKEND.md says GEMINI_API_KEY: accept both.
        key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or None
        demo_flag = os.getenv("DEMO_MODE", "false").strip().lower() in {"1", "true", "yes"}
        backend_dir = Path(__file__).resolve().parents[2]
        return cls(
            api_key=key,
            model=os.getenv("GEMINI_MODEL") or DEFAULT_MODEL,
            thinking_level=os.getenv("GEMINI_THINKING_LEVEL", DEFAULT_THINKING_LEVEL) or None,
            tts_model=os.getenv("GEMINI_TTS_MODEL") or None,
            tts_voice=os.getenv("GEMINI_TTS_VOICE") or "Kore",
            fallback_model=os.getenv("GEMINI_FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL) or None,
            azure_speech_key=os.getenv("AZURE_SPEECH_KEY") or None,
            azure_speech_region=os.getenv("AZURE_SPEECH_REGION") or None,
            elevenlabs_api_key=os.getenv("ELEVENLABS_API_KEY") or None,
            groq_api_key=os.getenv("GROQ_API_KEY") or None,
            groq_model=os.getenv("GROQ_MODEL") or None,
            text_first=(os.getenv("AI_TEXT_FIRST") or "groq").strip().lower(),  # groq | gemini
            elevenlabs_voice_id=os.getenv("ELEVENLABS_VOICE_ID") or None,
            elevenlabs_model=os.getenv("ELEVENLABS_MODEL") or None,
            azure_voices={lang: v for lang, v in (("darija", os.getenv("AZURE_VOICE_DARIJA")),
                                                  ("ar", os.getenv("AZURE_VOICE_AR")),
                                                  ("fr", os.getenv("AZURE_VOICE_FR"))) if v},
            demo_mode=demo_flag or not key,
            storage_dir=Path(os.getenv("STORAGE_DIR") or backend_dir / "storage"),
            demo_dir=Path(os.getenv("DEMO_DIR") or backend_dir / "data" / "demo"),
        )
