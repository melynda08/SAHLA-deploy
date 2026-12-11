import asyncio
import json

import pytest
from google.genai import types

from app.ai import gemini_client
from app.schemas.extraction import ExtractionSchema

VALID_EXTRACTION = {
    "document_type": "birth_certificate",
    "readable": True,
    "fields": [],
    "confidence": "high",
    "handwritten": False,
}


class FakeResponse:
    def __init__(self, text):
        self.text = text


class FakeModels:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0

    async def generate_content(self, **kwargs):
        self.calls += 1
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return FakeResponse(outcome)


class FakeAio:
    def __init__(self, outcomes):
        self.models = FakeModels(outcomes)
        self.closed = False

    async def aclose(self):
        self.closed = True


class FakeClient:
    def __init__(self, outcomes):
        self.aio = FakeAio(outcomes)


def valid_json():
    return json.dumps(VALID_EXTRACTION)


def setup_client(monkeypatch, outcomes):
    fake = FakeClient(outcomes)
    monkeypatch.setattr(gemini_client, "GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(gemini_client, "GEMINI_MODEL", "test-model")
    monkeypatch.setattr(gemini_client.genai, "Client", lambda **kwargs: fake)
    return fake


def test_invalid_json_is_retried_once(monkeypatch):
    fake = setup_client(monkeypatch, ["not-json", valid_json()])
    result = asyncio.run(
        gemini_client.generate_json(
            prompt="test", parts=[], response_model=ExtractionSchema, timeout_seconds=1
        )
    )
    assert result.document_type == "birth_certificate"
    assert fake.aio.models.calls == 2
    assert fake.aio.closed is True


def test_rate_limit_is_retried_once(monkeypatch):
    error = RuntimeError("rate limited")
    error.status_code = 429
    fake = setup_client(monkeypatch, [error, valid_json()])
    result = asyncio.run(
        gemini_client.generate_json(
            prompt="test",
            parts=[types.Part(text="page")],
            response_model=ExtractionSchema,
            timeout_seconds=1,
        )
    )
    assert result.readable is True
    assert fake.aio.models.calls == 2


def test_invalid_json_twice_raises_invalid_response(monkeypatch):
    fake = setup_client(monkeypatch, ["bad", "still-bad"])
    with pytest.raises(gemini_client.GeminiInvalidResponse):
        asyncio.run(
            gemini_client.generate_json(
                prompt="test",
                parts=[],
                response_model=ExtractionSchema,
                timeout_seconds=1,
            )
        )
    assert fake.aio.models.calls == 2


def test_missing_api_key_fails_without_calling_gemini(monkeypatch):
    monkeypatch.setattr(gemini_client, "GEMINI_API_KEY", "")
    with pytest.raises(gemini_client.GeminiUnavailable):
        asyncio.run(
            gemini_client.generate_json(
                prompt="test",
                parts=[],
                response_model=ExtractionSchema,
                timeout_seconds=1,
            )
        )


def test_request_timeout_is_reported_as_timeout(monkeypatch):
    fake = FakeClient([])

    async def never_finishes(**kwargs):
        await asyncio.sleep(1)

    fake.aio.models.generate_content = never_finishes
    monkeypatch.setattr(gemini_client, "GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(gemini_client, "GEMINI_MODEL", "test-model")
    monkeypatch.setattr(gemini_client.genai, "Client", lambda **kwargs: fake)
    with pytest.raises(gemini_client.GeminiTimeout):
        asyncio.run(
            gemini_client.generate_json(
                prompt="test",
                parts=[],
                response_model=ExtractionSchema,
                timeout_seconds=0.01,
            )
        )
    assert fake.aio.closed is True
