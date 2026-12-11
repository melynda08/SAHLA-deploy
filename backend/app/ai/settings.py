"""Environment settings for the AI module (see BACKEND.md §3)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_MODEL = "gemini-3.5-flash"  # override with GEMINI_MODEL. Measured 11 Dec: ~1.5 s with thinking "low"; 3.8-flash took 37 s
DEFAULT_FALLBACK_MODEL = "gemini-3.5-flash-lite"  # GEMINI_FALLBACK_MODEL, used when the main model is out of quota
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
            demo_mode=demo_flag or not key,
            storage_dir=Path(os.getenv("STORAGE_DIR") or backend_dir / "storage"),
            demo_dir=Path(os.getenv("DEMO_DIR") or backend_dir / "data" / "demo"),
        )
