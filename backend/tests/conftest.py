"""Tests never call the real Gemini API.

app/config.py loads the project's .env (which holds a real key). python-dotenv never overrides a
variable that is already set, so blanking the keys here, before any test imports the app, keeps
every test in demo mode unless it injects a fake client itself.
"""

import os

import pytest

for _key in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
    os.environ[_key] = ""


@pytest.fixture(autouse=True, scope="session")
def _no_real_gemini_client():
    from app import ai_runtime

    ai_runtime.ai_settings.cache_clear()
    ai_runtime.gemini_client.cache_clear()
    if ai_runtime.gemini_client() is not None:
        pytest.exit("A real Gemini client exists during tests: the API key leaked from .env.", 2)
    yield
