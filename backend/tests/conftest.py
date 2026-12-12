"""Tests never call a real AI API (Gemini, Groq, ElevenLabs, Azure).

app/config.py loads the project's .env (which holds a real key). python-dotenv never overrides a
variable that is already set, so blanking the keys here, before any test imports the app, keeps
every test in demo mode unless it injects a fake client itself.
"""

import os

import pytest

for _key in (
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "GROQ_API_KEY",
    "ELEVENLABS_API_KEY",
    "AZURE_SPEECH_KEY",
    "AZURE_SPEECH_REGION",
):
    os.environ[_key] = ""


@pytest.fixture(autouse=True, scope="session")
def _no_real_gemini_client():
    from app import ai_runtime

    ai_runtime.ai_settings.cache_clear()
    ai_runtime.gemini_client.cache_clear()
    ai_runtime.azure_speech.cache_clear()
    ai_runtime.elevenlabs_speech.cache_clear()
    if any(
        make() is not None
        for make in (
            ai_runtime.gemini_client,
            ai_runtime.azure_speech,
            ai_runtime.elevenlabs_speech,
        )
    ):
        pytest.exit(
            "A real AI client exists during tests: an API key leaked from .env.", 2
        )
    yield
