import json

import pytest
from fastapi.testclient import TestClient

import app.api.assistant as assistant_api
from app.main import app


@pytest.fixture
def assistant_client(tmp_path, monkeypatch):
    questions = tmp_path / "questions"
    responses = tmp_path / "responses"
    audio = tmp_path / "audio"
    questions.mkdir()
    responses.mkdir()
    audio.mkdir()
    monkeypatch.setattr(assistant_api, "QUESTIONS_DIR", questions)
    monkeypatch.setattr(assistant_api, "RESPONSES_DIR", responses)
    monkeypatch.setattr(
        assistant_api,
        "recorded_audio_path",
        lambda question_id: audio / f"{question_id}.wav",
    )
    client = TestClient(app)
    yield client, questions, responses, audio


def test_live_text_question_is_blocked_in_demo_mode(assistant_client, monkeypatch):
    client, *_ = assistant_client
    monkeypatch.setattr(assistant_api, "DEMO_MODE", True)
    response = client.post("/api/v1/assistant/ask", json={"question": "واش لازم؟"})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "demo_mode_live_unavailable"


def test_live_text_question_is_catalog_grounded_and_can_return_audio_url(
    assistant_client, monkeypatch
):
    client, *_ = assistant_client
    monkeypatch.setattr(assistant_api, "DEMO_MODE", False)

    async def fake_answer(**kwargs):
        return {
            "transcript": None,
            "answer": "Réponse vérifiée.",
            "answer_language": "fr",
            "procedure_id": "auto-entrepreneur-registration",
            "cited_requirement_ids": ["valid-id"],
            "out_of_scope": False,
            "audio_url": None,
            "demo": False,
        }

    async def fake_speech(*args):
        return "/api/v1/audio/abc"

    monkeypatch.setattr(assistant_api, "answer_text", fake_answer)
    monkeypatch.setattr(assistant_api, "synthesize", fake_speech)
    response = client.post(
        "/api/v1/assistant/ask", json={"question": "Question", "want_audio": True}
    )
    assert response.status_code == 200
    assert response.json()["audio_url"] == "/api/v1/audio/abc"
    assert response.json()["demo"] is False


def test_demo_question_returns_recorded_answer_without_ai(assistant_client):
    client, questions, responses, audio = assistant_client
    question_id = "demo-q-test"
    (questions / f"{question_id}.wav").write_bytes(b"recorded-question")
    (audio / f"{question_id}.wav").write_bytes(b"recorded-answer")
    (responses / f"{question_id}.json").write_text(
        json.dumps(
            {
                "transcript": "واش لازم؟",
                "answer": "لازمك وثائق.",
                "answer_language": "darija",
                "procedure_id": "auto-entrepreneur-registration",
                "cited_requirement_ids": ["req-id-card"],
                "out_of_scope": False,
                "audio_url": None,
                "demo": False,
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    listed = client.get("/api/v1/demo/questions")
    assert listed.status_code == 200
    assert listed.json() == [
        {"id": question_id, "language": "darija", "transcript": "واش لازم؟"}
    ]

    response = client.post(
        "/api/v1/assistant/ask-demo", json={"demo_question_id": question_id}
    )
    assert response.status_code == 200
    assert response.json()["demo"] is True
    assert response.json()["transcript"] == "واش لازم؟"
    assert response.json()["audio_url"] == f"/api/v1/audio/{question_id}"


def test_demo_question_rejects_path_traversal_and_unknown_id(assistant_client):
    client, *_ = assistant_client
    response = client.post(
        "/api/v1/assistant/ask-demo", json={"demo_question_id": "../secret"}
    )
    assert response.status_code == 404


def test_audio_question_enforces_demo_mode_before_gemini(assistant_client, monkeypatch):
    client, *_ = assistant_client
    monkeypatch.setattr(assistant_api, "DEMO_MODE", True)
    response = client.post(
        "/api/v1/assistant/ask-audio",
        files={"audio": ("question.webm", b"audio", "audio/webm")},
    )
    assert response.status_code == 409


def test_voice_question_rejects_invalid_audio(assistant_client, monkeypatch):
    client, *_ = assistant_client
    monkeypatch.setattr(assistant_api, "DEMO_MODE", False)
    monkeypatch.setattr(assistant_api, "_audio_duration_seconds", lambda data: -1.0)
    response = client.post(
        "/api/v1/assistant/ask-audio",
        files={"audio": ("question.wav", b"not-audio", "audio/wav")},
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "validation_error"


def test_voice_question_rejects_audio_over_60_seconds(assistant_client, monkeypatch):
    client, *_ = assistant_client
    monkeypatch.setattr(assistant_api, "DEMO_MODE", False)
    monkeypatch.setattr(assistant_api, "_audio_duration_seconds", lambda data: 61.0)
    response = client.post(
        "/api/v1/assistant/ask-audio",
        files={"audio": ("question.wav", b"audio", "audio/wav")},
    )
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "file_too_large"


def test_voice_question_requires_ffprobe_when_live(assistant_client, monkeypatch):
    client, *_ = assistant_client
    monkeypatch.setattr(assistant_api, "DEMO_MODE", False)
    monkeypatch.setattr(assistant_api, "_audio_duration_seconds", lambda data: None)
    response = client.post(
        "/api/v1/assistant/ask-audio",
        files={"audio": ("question.wav", b"audio", "audio/wav")},
    )
    assert response.status_code == 502


def test_tts_returns_null_when_optional_model_is_not_configured(
    assistant_client, monkeypatch
):
    client, *_ = assistant_client

    async def no_audio(text, language):
        return None

    monkeypatch.setattr(assistant_api, "synthesize", no_audio)
    response = client.post("/api/v1/tts", json={"text": "Bonjour", "language": "fr"})
    assert response.status_code == 200
    assert response.json() == {"audio_url": None}


def test_demo_response_file_must_contain_a_json_object(assistant_client):
    _client, _questions, responses, _audio = assistant_client
    (responses / "bad.json").write_text("[]", encoding="utf-8")
    assert assistant_api._question_response("bad") is None
