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
    monkeypatch.setattr(assistant_api, "DEMO_DIR", tmp_path)  # recorded text answers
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


def test_recorded_text_question_is_replayed_in_demo_mode(assistant_client, tmp_path, monkeypatch):
    """Henna's scripts/ai_record_demo.py records real answers to the demo text questions."""
    client, *_ = assistant_client
    monkeypatch.setattr(assistant_api, "DEMO_MODE", True)
    (tmp_path / "responses").mkdir(exist_ok=True)
    (tmp_path / "responses" / "assistant.json").write_text(
        json.dumps(
            {
                "واش لازم": {
                    "answer": {
                        "transcript": None,
                        "answer": "لازمك وثائق.",
                        "answer_language": "darija",
                        "procedure_id": "auto-entrepreneur-registration",
                        "cited_requirement_ids": [],
                        "out_of_scope": False,
                        "audio_url": None,
                    }
                }
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    response = client.post(
        "/api/v1/assistant/ask", json={"question": "واش لازم؟", "want_audio": False}
    )
    assert response.status_code == 200
    assert response.json()["demo"] is True
    assert response.json()["answer"] == "لازمك وثائق."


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
    # Relative to the API base URL, like every audio_url (contract).
    assert response.json()["audio_url"] == f"/audio/{question_id}"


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


def test_voice_question_works_without_ffprobe(assistant_client, monkeypatch):
    """No ffprobe on the demo laptop must not block every voice question (2 MB limit still applies)."""
    client, *_ = assistant_client
    monkeypatch.setattr(assistant_api, "DEMO_MODE", False)
    monkeypatch.setattr(assistant_api, "_audio_duration_seconds", lambda data: None)

    async def fake_answer(**kwargs):
        return {
            "transcript": "واش لازم؟",
            "answer": "لازمك وثائق.",
            "answer_language": "darija",
            "procedure_id": None,
            "cited_requirement_ids": [],
            "out_of_scope": True,
            "audio_url": None,
            "demo": False,
        }

    async def no_audio(*args):
        return None

    monkeypatch.setattr(assistant_api, "answer_audio", fake_answer)
    monkeypatch.setattr(assistant_api, "synthesize", no_audio)
    response = client.post(
        "/api/v1/assistant/ask-audio",
        files={"audio": ("question.wav", b"audio", "audio/wav")},
    )
    assert response.status_code == 200
    assert response.json()["transcript"] == "واش لازم؟"


def test_live_question_without_api_key_is_refused_not_invented(assistant_client, monkeypatch):
    client, *_ = assistant_client
    monkeypatch.setattr(assistant_api, "DEMO_MODE", False)
    monkeypatch.setattr(assistant_api.ai_runtime, "gemini_client", lambda: None)
    response = client.post("/api/v1/assistant/ask", json={"question": "Question"})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "demo_mode_live_unavailable"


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
