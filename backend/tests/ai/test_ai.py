"""AI module tests. No network: Gemini is replaced by fakes."""
import json
from pathlib import Path

import pytest
from google.genai import errors as genai_errors

from app.ai import assistant, translate, tts
from app.ai.assistant import _ModelAnswer, _ModelAudioAnswer
from app.ai.azure_speech import AzureSpeech
from app.ai.elevenlabs_speech import ElevenLabsSpeech
from app.ai.groq_client import GroqClient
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
    a = assistant.ask_text("q", CATALOG, FakeClient(model_answer(answer="Pour X :\\n- Document A", answer_language="fr")))
    assert a.answer == "Pour X :\n- Document A (à vérifier)"  # fixture items are to_verify


VERIFIED_CATALOG = [{**CATALOG[0], "requirements": [{**r, "status": "verified"} for r in CATALOG[0]["requirements"]]}]


def test_to_verify_mark_removed_when_every_cited_item_is_verified():
    raw = model_answer(answer="لازمك وثيقة وهمية أ (مازال ما تأكدناش)")
    assert assistant.ask_text("q", VERIFIED_CATALOG, FakeClient(raw)).answer == "لازمك وثيقة وهمية أ"
    assert "(مازال ما تأكدناش)" in assistant.ask_text("q", CATALOG, FakeClient(raw)).answer  # to_verify item: kept


def test_voice_with_groq_first_uses_gemini_for_transcript_then_text_path():
    groq = FakeGroq()
    sdk = FakeSdk(json.dumps({"transcript": "شحال نخلص الضريبة"}))
    c = GeminiClient("k", "main", backup=groq, text_first="groq", sdk_client=sdk)
    a = assistant.ask_audio(b"v", "audio/wav", CATALOG, c)
    assert a.transcript == "شحال نخلص الضريبة" and sdk.calls == 1 and len(groq.chats) == 1
    assert "شحال نخلص الضريبة" in groq.chats[0] and "FORCED LANGUAGE: answer in darija" in groq.chats[0]


def test_slow_gemini_transcript_uses_whisper(monkeypatch):
    import time as _t
    monkeypatch.setattr(assistant, "GEMINI_TRANSCRIPT_WAIT_S", 0.2)

    class SlowSdk(FakeSdk):
        def generate_content(self, **kw):
            _t.sleep(1)
            return super().generate_content(**kw)
    groq = FakeGroq()
    c = GeminiClient("k", "main", backup=groq, text_first="groq", sdk_client=SlowSdk(json.dumps({"transcript": "gemini"})))
    start = _t.monotonic()
    a = assistant.ask_audio(b"v", "audio/wav", CATALOG, c)
    assert a.transcript == "واش لازمني" and _t.monotonic() - start < 0.9  # Whisper's text, no waiting for Gemini


def test_translation_glossary_matches_despite_punctuation():
    gl = [{"fr": "Déclaration d’existence — série G n°8", "ar": "تصريح بالوجود — سلسلة G رقم 8", "darija": None}]
    out = translate._ModelTranslation(ar="إعلان الوجود G رقم 8 غير موقع", darija="تصريح بالوجود — سلسلة G رقم 8 ما موقعش")
    r = translate.translate_note("La déclaration d'existence série G n°8 n'est pas signée.", FakeClient(out), glossary=gl)
    assert r["ar"] == "La déclaration d'existence série G n°8 n'est pas signée."  # official name missing -> French
    assert r["darija"].startswith("تصريح بالوجود")


def test_latin_words_in_arabic_answer_trigger_one_retry():
    fake = FakeClient(model_answer(answer="لازمك وثيقة وهمية أ (condition)"), model_answer(answer="لازمك وثيقة وهمية أ (شرط)"))
    a = assistant.ask_text("wach lazem?", CATALOG, fake)
    assert a.answer.startswith("لازمك وثيقة وهمية أ (شرط)") and len(fake.calls) == 2
    assert not assistant.has_stray_latin("التسجيل في منصة ANAE وكاسنوس CASNOS، سلسلة G رقم 8")


def test_translation_fixes_split_article():
    out = translate._ModelTranslation(ar="ارجع لل شباك 3", darija="ارجع لل شباك 3")
    assert translate.translate_note("Revenez au guichet 3", FakeClient(out))["darija"] == "ارجع للشباك 3"


def test_procedure_id_in_text_becomes_its_title():
    raw = model_answer(answer="placeholder-procedure : il faut le document A", answer_language="fr")
    assert assistant.ask_text("q", CATALOG, FakeClient(raw)).answer == "Procédure fictive (test) :\nil faut le document A (à vérifier)"


def test_internal_ids_are_removed_from_the_answer_text():
    raw = model_answer(answer="لازمك:\n- وثيقة وهمية أ (req-doc-a)\n- وثيقة وهمية ب [req-doc-b]\n- ج req-doc-c")
    a = assistant.ask_text("q", CATALOG, FakeClient(raw))
    assert "req-" not in a.answer and a.answer.startswith("لازمك:\n- وثيقة وهمية أ\n- وثيقة وهمية ب\n- ج")


def test_to_verify_mark_is_put_in_the_answer_language():
    a = assistant.ask_text("q", CATALOG, FakeClient(model_answer(answer="جيب وثيقة وهمية أ (قيد التحقق)")))
    assert a.answer == "جيب وثيقة وهمية أ (مازال ما تأكدناش)"


@pytest.mark.parametrize("q,expected", [("chhal nkhalass impot?", True), ("wach lazemni", True), ("3andi dossier", True),
                                        ("Quels documents faut-il ?", False), ("واش لازمني", False)])
def test_latin_darija_detection(q, expected):
    assert assistant.looks_like_latin_darija(q) is expected


@pytest.mark.parametrize("q,expected", [("كيفاش نتسجل؟", True), ("واش لازمني", True), ("ما هي الوثائق المطلوبة؟", False)])
def test_arabic_script_darija_detection(q, expected):
    assert assistant.looks_like_darija(q) is expected


def test_latin_darija_question_gets_darija_fixed_text_even_if_model_says_ar():
    raw = model_answer(out_of_scope=True, answer_language="ar")
    a = assistant.ask_text("chhal nkhalass impot?", CATALOG, FakeClient(raw))
    assert a.answer_language == "darija" and a.answer == OUT_OF_SCOPE["darija"]


def test_darija_question_answered_in_french_is_asked_again_in_darija():
    fake = FakeClient(model_answer(answer_language="fr", answer="Il faut A"), model_answer())
    a = assistant.ask_text("wach lazem carte?", CATALOG, fake)
    assert a.answer_language == "darija" and len(fake.calls) == 2
    assert "FORCED LANGUAGE: answer in darija" in fake.calls[1]["contents"][0]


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


@pytest.mark.parametrize("err", [api_error(503), api_error(504), api_error(429), TimeoutError("slow")])
def test_slow_or_overloaded_main_model_switches_to_fallback_at_once(err):
    sdk = FakeSdk(err, GOOD)
    c = GeminiClient("k", "main", fallback_model="lite", sdk_client=sdk, sleep=lambda s: None)
    assert gen(c).answer and sdk.models_used == ["main", "lite"] and c.last_model == "lite"


def test_main_model_gets_half_the_time_when_a_fallback_exists():
    sdk = FakeSdk(GOOD)
    sdk.timeouts = []
    real = sdk.generate_content
    sdk.generate_content = lambda **kw: (sdk.timeouts.append(kw["config"].http_options.timeout), real(**kw))[1]
    c = GeminiClient("k", "main", fallback_model="lite", sdk_client=sdk)
    gen(c)
    assert sdk.timeouts == [10_000] and c.last_model == "main"  # 40 % of 20 s = 8 s, but Gemini's minimum is 10 s


def test_fallback_chain_tries_each_model_in_order():
    sdk = FakeSdk(api_error(504), api_error(400), GOOD)
    c = GeminiClient("k", "main", fallback_model="lite, other,main", sdk_client=sdk, sleep=lambda s: None)
    assert c.fallback_models == ["lite", "other"]
    with pytest.raises(AiModuleError):  # 400 on a fallback: a bad request, not worth another model
        gen(c)
    sdk = FakeSdk(api_error(504), api_error(429), api_error(429), GOOD)
    c = GeminiClient("k", "main", fallback_model="lite, other", sdk_client=sdk, sleep=lambda s: None)
    assert gen(c).answer and sdk.models_used == ["main", "lite", "lite", "other"] and c.last_model == "other"


def test_model_out_of_daily_quota_is_skipped_next_time():
    sdk = FakeSdk(daily_quota_error(), GOOD, GOOD)
    c = GeminiClient("k", "main", fallback_model="lite", sdk_client=sdk, sleep=lambda s: None)
    gen(c)
    gen(c)
    assert sdk.models_used == ["main", "lite", "lite"]


def test_quota_reset_time_comes_from_google_and_survives_a_restart(tmp_path):
    err = genai_errors.APIError(429, {"error": {"code": 429, "message": "quota", "status": "RESOURCE_EXHAUSTED", "details": [
        {"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier"}, {"retryDelay": "7200s"}]}})
    f = tmp_path / "q.json"
    c = GeminiClient("k", "main", fallback_model="lite", quota_file=f, sdk_client=FakeSdk(err, GOOD), sleep=lambda s: None)
    gen(c)
    import time as _t
    saved = json.loads(f.read_text())
    assert 7100 < saved["main"] - _t.time() <= 7200
    sdk = FakeSdk(GOOD)
    c2 = GeminiClient("k", "main", fallback_model="lite", quota_file=f, sdk_client=sdk)  # "restart"
    gen(c2)
    assert sdk.models_used == ["lite"]


def test_fallback_gets_one_retry_on_503():
    sdk = FakeSdk(api_error(504), api_error(503), GOOD)
    c = GeminiClient("k", "main", fallback_model="lite", sdk_client=sdk, sleep=lambda s: None)
    assert gen(c).answer and sdk.models_used == ["main", "lite", "lite"]


def test_all_models_failing_raises_the_last_error():
    sdk = FakeSdk(api_error(504), api_error(503), api_error(503))
    c = GeminiClient("k", "main", fallback_model="lite", sdk_client=sdk, sleep=lambda s: None)
    with pytest.raises(AiModuleError) as e:
        gen(c)
    assert e.value.code == "ai_unavailable" and sdk.models_used == ["main", "lite", "lite"]


def test_bad_request_does_not_use_fallback():
    sdk = FakeSdk(api_error(400))
    c = GeminiClient("k", "main", fallback_model="lite", sdk_client=sdk, sleep=lambda s: None)
    with pytest.raises(AiModuleError):
        gen(c)
    assert sdk.models_used == ["main"]


def test_504_is_ai_timeout_without_retry():
    c, sdk = client_with(api_error(504))
    with pytest.raises(AiModuleError) as e:
        gen(c)
    assert e.value.code == "ai_timeout" and sdk.calls == 1


def test_daily_quota_without_fallback_is_rate_limited_without_waiting():
    c, sdk = client_with(daily_quota_error())
    with pytest.raises(AiModuleError) as e:
        gen(c)
    assert e.value.code == "rate_limited" and sdk.calls == 1


class FakeGroq:
    model = "groq-model"

    def __init__(self):
        self.chats, self.transcripts = [], []

    def chat_json(self, *, system, text, output_model, timeout_s, temperature=0.2):
        self.chats.append(text)
        return output_model.model_validate_json(GOOD)

    def transcribe(self, audio, mime_type, *, timeout_s):
        self.transcripts.append(mime_type)
        return "واش لازمني"


def test_all_gemini_failing_uses_groq_then_goes_straight_to_groq():
    sdk = FakeSdk(api_error(504), api_error(503), api_error(503))
    groq = FakeGroq()
    c = GeminiClient("k", "main", fallback_model="lite", backup=groq, sdk_client=sdk, sleep=lambda s: None)
    assert gen(c).answer and c.last_model == "groq groq-model" and len(groq.chats) == 1
    assert gen(c).answer and sdk.calls == 3 and len(groq.chats) == 2  # Gemini down: not tried again


def test_text_first_groq_then_gemini_backup_and_audio_stays_on_gemini():
    groq = FakeGroq()
    sdk = FakeSdk(GOOD)
    c = GeminiClient("k", "main", backup=groq, text_first="groq", sdk_client=sdk)
    assert gen(c).answer and len(groq.chats) == 1 and sdk.calls == 0 and c.last_model == "groq groq-model"
    raw = _ModelAudioAnswer(**model_answer().model_dump(), transcript="واش").model_dump_json()
    sdk2 = FakeSdk(raw)
    c2 = GeminiClient("k", "main", backup=groq, text_first="groq", sdk_client=sdk2)
    assert assistant.ask_audio(b"v", "audio/wav", CATALOG, c2).transcript == "واش" and sdk2.calls == 1


def test_groq_failing_falls_back_to_gemini():
    class DownGroq(FakeGroq):
        def chat_json(self, **kw):
            raise AiModuleError("ai_unavailable", 502, True)
    sdk = FakeSdk(GOOD)
    c = GeminiClient("k", "main", backup=DownGroq(), text_first="groq", sdk_client=sdk)
    assert gen(c).answer and c.last_model == "main"


def test_bad_request_is_not_sent_to_groq():
    groq = FakeGroq()
    c = GeminiClient("k", "main", backup=groq, sdk_client=FakeSdk(api_error(400)), sleep=lambda s: None)
    with pytest.raises(AiModuleError):
        gen(c)
    assert groq.chats == []


def test_voice_question_when_gemini_is_down_uses_whisper_then_groq():
    sdk = FakeSdk(api_error(504), api_error(503), api_error(503))
    groq = FakeGroq()
    c = GeminiClient("k", "main", fallback_model="lite", backup=groq, sdk_client=sdk, sleep=lambda s: None)
    a = assistant.ask_audio(b"voice", "audio/webm;codecs=opus", CATALOG, c)
    assert a.transcript == "واش لازمني" and a.cited_requirement_ids == ["req-doc-a"]
    assert groq.transcripts == ["audio/webm"] and "واش لازمني" in groq.chats[0]
    assert "FORCED LANGUAGE: answer in darija" in groq.chats[0]


def test_groq_client_request_and_parsing():
    seen = []

    def opener(request, timeout):
        seen.append(request)
        content = json.dumps({"choices": [{"message": {"content": GOOD}}]}).encode()
        return FakeHttpResponse(content)
    g = GroqClient("gk", opener=opener)
    out = g.chat_json(system="S", text="Q", output_model=_ModelAnswer, timeout_s=20)
    body = json.loads(seen[0].data)
    assert out.cited_requirement_ids == ["req-doc-a"] and seen[0].get_header("Authorization") == "Bearer gk"
    assert body["model"] == "openai/gpt-oss-120b" and body["response_format"] == {"type": "json_object"}
    assert body["reasoning_effort"] == "low"
    assert body["messages"][0]["content"].startswith("S") and "cited_requirement_ids" in body["messages"][0]["content"]


def test_groq_rate_limit_moves_to_the_next_groq_model():
    import urllib.error
    calls = []

    def opener(request, timeout):
        model = json.loads(request.data)["model"]
        calls.append(model)
        if model == "a":
            raise urllib.error.HTTPError("u", 429, "tpm", {}, None)
        return FakeHttpResponse(json.dumps({"choices": [{"message": {"content": GOOD}}]}).encode())
    g = GroqClient("gk", model="a, b", opener=opener)
    assert g.chat_json(system="S", text="Q", output_model=_ModelAnswer, timeout_s=20).answer
    assert calls == ["a", "b"] and g.model == "b"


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
    tts_voice = "Kore"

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


class FakeHttpResponse:
    def __init__(self, data):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self, n=-1):
        if n < 0:
            data, self.data = self.data, b""
            return data
        data, self.data = self.data[:n], self.data[n:]
        return data


def azure_with(outcome):
    seen = []

    def opener(request, timeout):
        seen.append((request, timeout))
        if isinstance(outcome, Exception):
            raise outcome
        return FakeHttpResponse(outcome)
    return AzureSpeech("key", "WestEurope", opener=opener), seen


def test_azure_request_uses_algerian_voice_and_escapes_text():
    az, seen = azure_with(b"RIFF....WAVE")
    assert az.speak("لازمك <b> & هادو", "darija").startswith(b"RIFF")
    req, timeout = seen[0]
    body = req.data.decode()
    assert req.full_url == "https://westeurope.tts.speech.microsoft.com/cognitiveservices/v1"
    assert "ar-DZ-AminaNeural" in body and 'xml:lang="ar-DZ"' in body and "&lt;b&gt; &amp;" in body
    assert req.get_header("Ocp-apim-subscription-key") == "key" and timeout == 10
    assert "fr-FR" in az.ssml("Bonjour", "fr")


def test_azure_errors_become_module_errors():
    import urllib.error
    for exc, code in [(urllib.error.HTTPError("u", 401, "no", {}, None), "ai_unavailable"),
                      (urllib.error.HTTPError("u", 429, "slow", {}, None), "rate_limited"),
                      (urllib.error.URLError(TimeoutError()), "ai_timeout"),
                      (urllib.error.URLError("dns"), "ai_unavailable")]:
        with pytest.raises(AiModuleError) as e:
            azure_with(exc)[0].speak("x", "ar")
        assert e.value.code == code
    with pytest.raises(AiModuleError) as e:
        azure_with(b"<html>")[0].speak("x", "ar")
    assert e.value.code == "ai_invalid_response"


def test_synthesize_prefers_azure_then_gemini_then_none(tmp_path):
    az, seen = azure_with(b"RIFF-azure")
    gem = FakeTtsClient()
    url = tts.synthesize("سلام", "darija", gem, tmp_path, azure=az)
    assert tts.audio_path(url.rsplit("/", 1)[1], tmp_path).read_bytes() == b"RIFF-azure" and gem.calls == 0
    assert tts.synthesize("سلام", "darija", gem, tmp_path, azure=az) == url and len(seen) == 1  # cached
    import urllib.error
    broken, _ = azure_with(urllib.error.URLError("down"))
    assert tts.synthesize("سلام", "darija", gem, tmp_path, azure=broken) == url  # cached Azure audio still served
    url2 = tts.synthesize("صباح الخير", "darija", gem, tmp_path, azure=broken)
    assert url2 and url2 != url and gem.calls == 1  # Azure down, new text -> Gemini voice
    assert tts.synthesize("مساء الخير", "darija", None, tmp_path, azure=broken) is None  # -> browser voice


def eleven_with(outcome):
    seen = []

    def opener(request, timeout):
        seen.append((request, timeout))
        if isinstance(outcome, Exception):
            raise outcome
        return FakeHttpResponse(outcome)
    return ElevenLabsSpeech("xi", voice_id="v1", opener=opener), seen


def test_elevenlabs_request_and_wav_wrapping():
    el, seen = eleven_with(b"\x00\x01" * 500)
    wav = el.speak("لازمك", "darija")
    req, _ = seen[0]
    assert wav[:4] == b"RIFF"
    assert req.full_url == "https://api.elevenlabs.io/v1/text-to-speech/v1?output_format=pcm_24000"
    assert req.get_header("Xi-api-key") == "xi"
    body = json.loads(req.data)
    assert body == {"text": "لازمك", "model_id": "eleven_v4", "language_code": "ar"}


def test_elevenlabs_errors_and_json_body():
    import urllib.error
    with pytest.raises(AiModuleError) as e:
        eleven_with(urllib.error.HTTPError("u", 401, "no", {}, None))[0].speak("x", "fr")
    assert e.value.code == "ai_unavailable"
    with pytest.raises(AiModuleError) as e:
        eleven_with(b'{"detail": "quota_exceeded"}' + b" " * 200)[0].speak("x", "fr")
    assert e.value.code == "ai_invalid_response"


def test_synthesize_order_azure_then_elevenlabs(tmp_path):
    import urllib.error
    broken_az, _ = azure_with(urllib.error.URLError("down"))
    el, seen = eleven_with(b"\x00\x01" * 500)
    url = tts.synthesize("سلام", "darija", None, tmp_path, azure=broken_az, elevenlabs=el)
    assert url and len(seen) == 1


def test_stream_url_at_once_then_first_get_streams_and_caches(tmp_path):
    el, seen = eleven_with(b"ID3" + b"\x01" * 9000)
    url = tts.prepare_stream("سلام", "darija", tmp_path, el)
    audio_id = url.rsplit("/", 1)[1]
    assert seen == [] and tts.audio_path(audio_id, tmp_path) is None  # nothing generated yet
    chunks = tts.open_pending_stream(audio_id, tmp_path, el)
    assert b"".join(chunks).startswith(b"ID3") and "/stream?output_format=mp3" in seen[0][0].full_url
    path = tts.audio_path(audio_id, tmp_path)
    assert path.suffix == ".mp3" and tts.media_type(path) == "audio/mpeg"
    assert tts.prepare_stream("سلام", "darija", tmp_path, el) == url  # cached: same url, no new pending job
    assert tts.open_pending_stream(audio_id, tmp_path, el) is None


def test_pcm_stream_is_cached_as_wav_and_replayed_as_pcm(tmp_path):
    pcm = b"\x01\x02" * 6000
    el, seen = eleven_with(pcm)
    audio_id = tts.prepare_stream("سلام", "darija", tmp_path, el).rsplit("/", 1)[1]
    assert b"".join(tts.open_pending_stream(audio_id, tmp_path, el, pcm=True)) == pcm
    assert "output_format=pcm_24000" in seen[0][0].full_url
    assert tts.audio_path(audio_id, tmp_path).suffix == ".wav"
    assert tts.pcm_from_cache(audio_id, tmp_path) == pcm


def test_stream_refused_before_first_byte_raises_and_unknown_id_is_none(tmp_path):
    import urllib.error
    el, _ = eleven_with(urllib.error.HTTPError("u", 401, "quota", {}, None))
    audio_id = tts.prepare_stream("سلام", "darija", tmp_path, el).rsplit("/", 1)[1]
    with pytest.raises(AiModuleError):
        tts.open_pending_stream(audio_id, tmp_path, el)
    assert tts.open_pending_stream("0" * 32, tmp_path, el) is None
    assert tts.open_pending_stream("../x", tmp_path, el) is None
    assert tts.prepare_stream("سلام", "darija", tmp_path, None) is None


def test_audio_path_rejects_traversal(tmp_path):
    assert tts.audio_path("../../etc/passwd", tmp_path) is None


def test_finalize_darija_algerian_words_and_heading_line():
    from app.ai.assistant import _ModelAnswer, finalize
    catalog = [{"id": "casnos-affiliation", "title": {"fr": "Affiliation", "ar": "انتساب", "darija": "التصريح عند كاسنوس"},
                "requirements": [{"id": "req-a", "status": "verified"}]}]
    raw = _ModelAnswer(answer="التصريح عند كاسنوس: خاصك تصرّح دابا", answer_language="darija",
                       procedure_id="casnos-affiliation", cited_requirement_ids=["req-a"],
                       out_of_scope=False, asks_which_procedure=False)
    out = finalize(raw, catalog)
    assert out.answer == "التصريح عند كاسنوس:\nلازمك تصرّح دروك"


def test_groq_bad_json_400_retries_then_moves_to_the_next_model():
    import io
    import urllib.error
    calls = []

    def opener(request, timeout):
        model = json.loads(request.data)["model"]
        calls.append(model)
        if model == "a":
            body = io.BytesIO(b'{"error":{"message":"Failed to validate JSON.","code":"json_validate_failed"}}')
            raise urllib.error.HTTPError("u", 400, "bad", {}, body)
        return FakeHttpResponse(json.dumps({"choices": [{"message": {"content": GOOD}}]}).encode())
    g = GroqClient("gk", model="a, b", opener=opener)
    assert g.chat_json(system="S", text="Q", output_model=_ModelAnswer, timeout_s=20).answer
    assert calls == ["a", "a", "b"]


def test_arabic_inside_french_answer_triggers_one_retry():
    fake = FakeClient(model_answer(answer="Il faut : وثيقة وهمية أ", answer_language="fr"),
                      model_answer(answer="Il faut : document A", answer_language="fr"))
    a = assistant.ask_text("Quels documents ?", CATALOG, fake)
    assert a.answer.startswith("Il faut : document A") and len(fake.calls) == 2


def test_guess_procedure_and_msa_detection():
    cat = [{"id": "anae-registration"}, {"id": "casnos-affiliation"}, {"id": "dgi-fiscal-file"}]
    assert assistant.guess_procedure("Quelles conditions pour devenir auto-entrepreneur ?", cat) == "anae-registration"
    assert assistant.guess_procedure("wach lazem carte auto-entrepreneur l CASNOS?", cat) is None  # two names
    assert assistant.guess_procedure("chhal nkhalass impôt?", cat) is None
    assert assistant.looks_like_msa("ما هي الوثائق المطلوبة لفتح الملف الجبائي؟")
    assert not assistant.looks_like_msa("واش لازمني باش نفتح الملف الجبائي؟")


def test_groq_tries_every_key_before_the_next_model():
    import urllib.error
    calls = []

    def opener(request, timeout):
        calls.append((json.loads(request.data)["model"], request.get_header("Authorization")))
        if request.get_header("Authorization") == "Bearer k1":
            raise urllib.error.HTTPError("u", 429, "tpd", {}, None)
        return FakeHttpResponse(json.dumps({"choices": [{"message": {"content": GOOD}}]}).encode())
    g = GroqClient("k1, k2", model="a, b", opener=opener)
    assert g.chat_json(system="S", text="Q", output_model=_ModelAnswer, timeout_s=20).answer
    assert calls == [("a", "Bearer k1"), ("a", "Bearer k2")] and g.model == "a"


def test_unverified_item_always_gets_the_to_verify_mark():
    a = assistant.ask_text("q", CATALOG, FakeClient(model_answer(answer="G8: 30 jours", answer_language="fr")))
    assert a.answer.endswith("(à vérifier)")


def test_cut_answer_is_replaced_by_the_official_list():
    a = assistant.ask_text("q", CATALOG, FakeClient(model_answer(answer="لازمك")))
    assert a.answer.splitlines()[0].endswith(":") and "وثيقة وهمية أ" in a.answer and not a.out_of_scope


def test_mixed_language_after_retry_becomes_the_official_list():
    bad = model_answer(answer="30 jours après le début (mazel ma تأكدناش)")
    a = assistant.ask_text("chhal 3andi wa9t?", CATALOG, FakeClient(bad, bad))
    assert not assistant.has_stray_latin(a.answer) and "وثيقة وهمية أ" in a.answer
