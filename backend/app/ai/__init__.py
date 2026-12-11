"""SAHLA AI module (P2). Public interface for the backend routers: see README.md in this folder."""
from .assistant import AssistantAnswer, ask_audio, ask_text, recorded_answer
from .catalog import all_labels, load_catalog
from .errors import AiModuleError
from .gemini_client import GeminiClient
from .settings import AiSettings
from .translate import translate_note
from .tts import audio_path, synthesize


def make_client(settings: AiSettings) -> GeminiClient | None:
    """None in demo mode (no key or DEMO_MODE=true)."""
    if settings.demo_mode or not settings.api_key:
        return None
    return GeminiClient(
        settings.api_key, settings.model, thinking_level=settings.thinking_level, tts_model=settings.tts_model, tts_voice=settings.tts_voice,
        fallback_model=settings.fallback_model,
    )


__all__ = [
    "AiModuleError", "AiSettings", "AssistantAnswer", "GeminiClient", "all_labels", "ask_audio", "ask_text",
    "audio_path", "load_catalog", "make_client", "recorded_answer", "synthesize", "translate_note",
]
