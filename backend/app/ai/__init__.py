"""SAHLA AI module (P2). Public interface for the backend routers: see README.md in this folder."""
from .assistant import AssistantAnswer, ask_audio, ask_text, recorded_answer
from .catalog import all_labels, load_catalog
from .errors import AiModuleError
from .gemini_client import GeminiClient
from .settings import AiSettings
from .translate import translate_note
from .azure_speech import AzureSpeech
from .elevenlabs_speech import ElevenLabsSpeech
from .groq_client import GroqClient
from .tts import audio_path, synthesize


def make_azure_speech(settings: AiSettings) -> AzureSpeech | None:
    """Algerian TTS voice, or None when AZURE_SPEECH_KEY / AZURE_SPEECH_REGION are not set."""
    if not (settings.azure_speech_key and settings.azure_speech_region):
        return None
    return AzureSpeech(settings.azure_speech_key, settings.azure_speech_region, voices=settings.azure_voices)


def make_elevenlabs_speech(settings: AiSettings) -> ElevenLabsSpeech | None:
    """Natural voice, or None when ELEVENLABS_API_KEY is not set."""
    if not settings.elevenlabs_api_key:
        return None
    return ElevenLabsSpeech(settings.elevenlabs_api_key, voice_id=settings.elevenlabs_voice_id, model=settings.elevenlabs_model)


def make_client(settings: AiSettings) -> GeminiClient | None:
    """None in demo mode (no key or DEMO_MODE=true)."""
    if settings.demo_mode or not settings.api_key:
        return None
    return GeminiClient(
        settings.api_key, settings.model, thinking_level=settings.thinking_level, tts_model=settings.tts_model, tts_voice=settings.tts_voice,
        fallback_model=settings.fallback_model,
        backup=GroqClient(settings.groq_api_key, model=settings.groq_model) if settings.groq_api_key else None,
        quota_file=settings.storage_dir / "gemini_quota.json",
        text_first=settings.text_first,
    )


__all__ = [
    "AiModuleError", "AiSettings", "AssistantAnswer", "AzureSpeech", "ElevenLabsSpeech", "GeminiClient", "GroqClient", "all_labels", "ask_audio", "ask_text",
    "audio_path", "load_catalog", "make_azure_speech", "make_client", "make_elevenlabs_speech", "recorded_answer", "synthesize", "translate_note",
]
