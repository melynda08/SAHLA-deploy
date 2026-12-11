"""AI module tests. No network: Gemini is replaced by fakes."""
import json
from pathlib import Path

import pytest
from google.genai import errors as genai_errors

from app.ai import assistant, translate, tts
from app.ai.assistant import _ModelAnswer, _ModelAudioAnswer
from app.ai.catalog import load_catalog
from app.ai.errors import AiModuleError
from app.ai.gemini_client import GeminiClient
from app.ai.messages import OUT_OF_SCOPE, WHICH_PROCEDURE

FIXTURES = Path(__file__).parent.parent / "fixtures" / "procedures"
CATALOG = load_catalog(FIXTURES)


class FakeClient:
    """Stands in for GeminiClient.generate_json: returns queued results or raises queued errors."""
    def __init__(self, *results, tts_model=None):
        self.results = list(results)
        self.calls = []
        self.tts_model = tts_model

    def generate_json(self, **kwargs):
        self.calls.append(kwargs)
        r = self.results.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def model_answer(**kw):
    base = dict(answer="جيب وثيقة وهمية أ", answer_language="darija", procedure_id="placeholder-procedure",
                cited_requirement_ids=["req-doc-a"], out_of_scope=False)
    return _ModelAnswer(**{**base, **kw})


# ---- assistant guardrails --------------------------------------------------------
def test_answer_in_scope_keeps_valid_citations():
    a = assistant.ask_text("wach lazem?", CATALOG, FakeClient(model_answer()))
    assert a.out_of_scope is False
    assert a.cited_requirement_ids == ["req-doc-a"]
    assert a.procedure_id == "placeholder-procedure"
    assert a.demo is False and a.audio_url is None and a.transcript is None


def test_literal_backslash_n_becomes_a_line_break():
    a = assistant.ask_text("q", CATALOG, FakeClient(model_answer(answer="Pour X :\\n- A")))
    assert a.answer == "Pour X :\n- A"


def test_unknown_citations_are_removed_and_deduped():
    raw = model_answer(cited_requirement_ids=["req-invented", "req-doc-b", "req-doc-b", "req-doc-a"])
    a = assistant.ask_text("q", CATALOG, FakeClient(raw))
    assert a.cited_requirement_ids == ["req-doc-b", "req-doc-a"]


def test_unknown_procedure_is_inferred_from_citations():
    a = assistant.ask_text("q", CATALOG, FakeClient(model_answer(procedure_id="invented-proc")))
    assert a.procedure_id == "placeholder-procedure"


def test_nothing_valid_becomes_out_of_scope_with_fixed_text():
    raw = model_answer(procedure_id="invented", cited_requirement_ids=["req-invented"], answer="lazmek passport")
    a = assistant.ask_text("q", CATALOG, FakeClient(raw))
    assert a.out_of_scope is True
    assert a.answer == OUT_OF_SCOPE["darija"]
    assert a.cited_requirement_ids == [] and a.procedure_id is None


def test_model_out_of_scope_uses_fixed_text_in_its_language():
    raw = model_answer(out_of_scope=True, answer_language="fr", answer="invented text")
    a = assistant.ask_text("q", CATALOG, FakeClient(raw))
    assert a.out_of_scope is True and a.answer == OUT_OF_SCOPE["fr"] and a.answer_language == "fr"


TWO_PROCS = CATALOG + [{**CATALOG[0], "id": "other-proc", "title": {"fr": "Autre", "ar": "آخر", "darija": "واحد آخر"},
                        "requirements": []}]


def test_which_procedure_uses_fixed_text_and_catalog_titles():
    raw = model_answer(asks_which_procedure=True, procedure_id=None, cited_requirement_ids=[], answer="invented")
    a = assistant.ask_text("wach lazem?", TWO_PROCS, FakeClient(raw))
    assert a.out_of_scope is False and a.procedure_id is None and a.cited_requirement_ids == []
    assert a.answer.startswith(WHICH_PROCEDURE["darija"]) and "واحد آخر" in a.answer and "invented" not in a.answer


def test_which_procedure_ignored_with_one_procedure_or_citations():
    raw = model_answer(asks_which_procedure=True, procedure_id=None, cited_requirement_ids=[])
    assert assistant.ask_text("q", CATALOG, FakeClient(raw)).out_of_scope is True  # one procedure: no question
    raw = model_answer(asks_which_procedure=True)  # it cited requirements: a real answer
    assert assistant.ask_text("q", TWO_PROCS, FakeClient(raw)).cited_requirement_ids == ["req-doc-a"]


def test_prompt_contains_catalog_hint_and_delimited_question():
    fake = FakeClient(model_answer())
    assistant.ask_text("wach lazem", CATALOG, fake, language_hint="fr", procedure_id="placeholder-procedure")
    prompt = fake.calls[0]["contents"][0]
    assert "req-doc-a" in prompt and "FORCED LANGUAGE: answer in fr" in prompt
    assert "<<<\nwach lazem\n>>>" in prompt
    assert fake.calls[0]["timeout_s"] == 20


@pytest.mark.parametrize("q", ["", "   ", "x" * 1001])
def test_invalid_question_rejected(q):
    with pytest.raises(AiModuleError) as e:
        assistant.ask_text(q, CATALOG, FakeClient())
    assert e.value.code == "validation_error" and e.value.http_status == 400


def test_audio_returns_transcript_and_uses_audio_timeout():
    raw = _ModelAudioAnswer(**model_answer().model_dump(), transcript=" واش لازم ")
    fake = FakeClient(raw)
    a = assistant.ask_audio(b"fake-audio", "audio/webm;codecs=opus", CATALOG, fake)
    assert a.transcript == "واش لازم"
    assert fake.calls[0]["timeout_s"] == 30


def test_audio_validation():
    with pytest.raises(AiModuleError) as e:
        assistant.ask_audio(b"x", "video/mp4", CATALOG, FakeClient())
    assert e.value.code == "validation_error"
    with pytest.raises(AiModuleError) as e:
        assistant.ask_audio(b"x" * (2 * 1024 * 1024 + 1), "audio/ogg", CATALOG, FakeClient())
    assert e.value.code == "file_too_large" and e.value.http_status == 413


def test_recorded_answer_demo_mode(tmp_path):
    (tmp_path / "responses").mkdir()
    rec = {assistant.normalize_question("Wach lazem?"): {"answer": {
        "answer": "x", "answer_language": "darija", "procedure_id": "placeholder-procedure",
        "cited_requirement_ids": ["req-doc-a"], "out_of_scope": False}}}
    (tmp_path / "responses" / "assistant.json").write_text(json.dumps(rec), encoding="utf-8")
    assert assistant.recorded_answer("  wach LAZEM ", tmp_path).demo is True
    with pytest.raises(AiModuleError) as e:
        assistant.recorded_answer("autre question", tmp_path)
    assert e.value.code == "demo_mode_live_unavailable" and e.value.http_status == 409


# ---- gemini client: retries and errors ----------------------------------------------
class FakeResponse:
    def __init__(self, text):
        self.text = text


class FakeSdk:
    def __init__(self, *outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0
        self.models = self

    def generate_content(self, **kwargs):
        self.calls += 1
        self.models_used = getattr(self, "models_used", []) + [kwargs["model"]]
        o = self.outcomes.pop(0)
        if isinstance(o, Exception):
            raise o
        return FakeResponse(o)


def api_error(code):
    return genai_errors.APIError(code, {"error": {"code": code, "message": "x", "status": "X"}})


def client_with(*outcomes):
    sdk = FakeSdk(*outcomes)
    return GeminiClient("k", "m", sdk_client=sdk, sleep=lambda s: None), sdk


GOOD = model_answer().model_dump_json()


def gen(client):
    return client.generate_json(contents=["q"], output_model=_ModelAnswer, system="s", timeout_s=20)


def test_429_then_success():
    c, sdk = client_with(api_error(429), GOOD)
    assert gen(c).answer and sdk.calls == 2


def daily_quota_error():
    msg = {"error": {"code": 429, "message": "quota", "status": "RESOURCE_EXHAUSTED",
                     "details": [{"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier"}]}}
    return genai_errors.APIError(429, msg)


def test_daily_quota_switches_to_fallback_model_at_once():
    sdk = FakeSdk(daily_quota_error(), GOOD)
    c = GeminiClient("k", "main", fallback_model="lite", sdk_client=sdk, sleep=lambda s: None)
    assert gen(c).answer and sdk.models_used == ["main", "lite"]


def test_two_errors_on_main_model_then_fallback():
    sdk = FakeSdk(api_error(503), api_error(503), GOOD)
    c = GeminiClient("k", "main", fallback_model="lite", sdk_client=sdk, sleep=lambda s: None)
    assert gen(c).answer and sdk.models_used == ["main", "main", "lite"]


def test_daily_quota_without_fallback_is_rate_limited_without_waiting():
    c, sdk = client_with(daily_quota_error())
    with pytest.raises(AiModuleError) as e:
        gen(c)
    assert e.value.code == "rate_limited" and sdk.calls == 1


def test_500_twice_is_ai_unavailable():
    c, _ = client_with(api_error(500), api_error(503))
    with pytest.raises(AiModuleError) as e:
        gen(c)
    assert e.value.code == "ai_unavailable" and e.value.retryable and e.value.http_status == 502


def test_400_is_not_retried():
    c, sdk = client_with(api_error(400))
    with pytest.raises(AiModuleError) as e:
        gen(c)
    assert sdk.calls == 1 and e.value.retryable is False


def test_timeout_is_ai_timeout_without_retry():
    c, sdk = client_with(TimeoutError("slow"))
    with pytest.raises(AiModuleError) as e:
        gen(c)
    assert e.value.code == "ai_timeout" and e.value.http_status == 504 and sdk.calls == 1


def test_invalid_json_then_valid():
    c, sdk = client_with("not json", GOOD)
    assert gen(c).answer and sdk.calls == 2


def test_invalid_json_twice_is_502():
    c, _ = client_with("{}", "nope")
    with pytest.raises(AiModuleError) as e:
        gen(c)
    assert e.value.code == "ai_invalid_response" and e.value.http_status == 502
    assert e.value.to_error_body()["error"]["message"]["darija"]


# ---- translation ------------------------------------------------------------------
GLOSSARY = [r["label"] for r in CATALOG[0]["requirements"]]


def test_translation_ok():
    out = translate._ModelTranslation(ar="أحضر وثيقة وهمية أ قبل 15 يومًا", darija="جيب وثيقة وهمية أ قبل 15 يوم")
    r = translate.translate_note("Apportez le Document fictif A sous 15 jours", FakeClient(out), glossary=GLOSSARY)
    assert r["ar"].startswith("أحضر") and r["darija"].startswith("جيب")


def test_translation_changed_number_falls_back_to_french_for_that_language():
    out = translate._ModelTranslation(ar="خلال 15 يومًا", darija="في 51 يوم")
    r = translate.translate_note("Sous 15 jours", FakeClient(out))
    assert r["ar"] == "خلال 15 يومًا" and r["darija"] == "Sous 15 jours"


def test_translation_arabic_indic_digits_are_accepted():
    out = translate._ModelTranslation(ar="خلال ١٥ يومًا", darija="في 15 يوم")
    assert translate.translate_note("Sous 15 jours", FakeClient(out))["ar"] == "خلال ١٥ يومًا"


def test_translation_missing_document_name_falls_back():
    out = translate._ModelTranslation(ar="أحضر الوثيقة", darija="جيب وثيقة وهمية أ")
    r = translate.translate_note("Apportez le Document fictif A", FakeClient(out), glossary=GLOSSARY)
    assert r["ar"] == "Apportez le Document fictif A" and r["darija"] == "جيب وثيقة وهمية أ"


def test_translation_document_name_with_article_is_accepted():
    out = translate._ModelTranslation(ar="صورة ووثيقة وهمية أ", darija="بالوثيقة الوهمية أ")
    r = translate.translate_note("Il manque le Document fictif A", FakeClient(out), glossary=GLOSSARY)
    assert r["ar"] == "صورة ووثيقة وهمية أ" and r["darija"] == "بالوثيقة الوهمية أ"
    assert not translate.keeps_facts("x", "وثيقة وهمية أخرى", ["وثيقة وهمية أ"])  # another word, not the name


def test_translation_ai_error_keeps_french():
    err = AiModuleError("ai_timeout", 504, True)
    assert translate.translate_note("Bonjour", FakeClient(err)) == {"fr": "Bonjour", "ar": "Bonjour", "darija": "Bonjour"}


# ---- tts ----------------------------------------------------------------------------
class FakeTtsClient:
    tts_model = "tts"

    def __init__(self, fail=False):
        self.fail, self.calls = fail, 0

    def generate_speech(self, text):
        self.calls += 1
        if self.fail:
            raise AiModuleError("ai_unavailable", 502, True)
        return b"\x00\x01" * 100, "audio/L16;codec=pcm;rate=24000"


def test_tts_caches_and_writes_wav(tmp_path):
    c = FakeTtsClient()
    url = tts.synthesize("سلام", "darija", c, tmp_path)
    assert url and url == tts.synthesize("سلام", "darija", c, tmp_path) and c.calls == 1
    path = tts.audio_path(url.rsplit("/", 1)[1], tmp_path)
    assert path.read_bytes()[:4] == b"RIFF"


def test_tts_failure_or_no_model_returns_none(tmp_path):
    assert tts.synthesize("سلام", "darija", FakeTtsClient(fail=True), tmp_path) is None
    assert tts.synthesize("سلام", "darija", None, tmp_path) is None


def test_audio_path_rejects_traversal(tmp_path):
    assert tts.audio_path("../../etc/passwd", tmp_path) is None
