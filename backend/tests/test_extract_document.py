"""Tests for document extraction (Person 3).

Gemini is replaced by a fake `generate` function: these tests check OUR code (prompt, files, resize,
masking, cache, errors, output shape). They are not AI results.
"""

import asyncio
import json
from io import BytesIO

import pytest
from PIL import Image
from pydantic import ValidationError

from app.ai import extraction_gemini
from app.ai.extract_document import (
    REDACTED,
    DemoExtractionProvider,
    DemoRecordingMissingError,
    ExtractionProvider,
    ExtractionUnavailableError,
    build_prompt,
    file_hashes,
    mask_text,
    prepare_file,
    procedure_document_types,
)

PROCEDURE = {
    "id": "test-auto-entrepreneur",
    "requirements": [
        {
            "id": "req-id-card",
            "document_type": "national_id_card",
            "label": {"fr": "Carte d'identité", "ar": "بطاقة التعريف"},
            "required": True,
            "must_not_be_expired": True,
            "required_fields": ["full_name", "expiry_date"],
            "status": "to_verify",
        },
        {
            "id": "req-birth",
            "document_type": "birth_certificate",
            "label": {"fr": "Extrait de naissance"},
            "required": True,
            "must_not_be_expired": False,
            "required_fields": ["full_name", "birth_date"],
            "status": "to_verify",
        },
    ],
}

GOOD_ANSWER = {
    "document_type": "national_id_card",
    "readable": True,
    "unreadable_reason": None,
    "name_on_document_raw": "Fatma Benali",
    "issue_date_raw": "15/03/2019",
    "expiry_date_raw": "15 mars 2024",
    "issuing_authority": "Commune fictive de Sahla",
    "fields": [
        {"key": "full_name", "value": "Fatma Benali"},
        {"key": "expiry_date", "value": "15 mars 2024"},
        {"key": "national_id_number", "value": "109876543210987654"},
    ],
    "handwritten": False,
    "confidence": "high",
}


class FakeGemini:
    def __init__(self, *answers):
        self.answers = list(answers)
        self.calls = []

    async def __call__(self, prompt, parts, schema):
        self.calls.append({"prompt": prompt, "parts": parts, "schema": schema})
        answer = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        if isinstance(answer, Exception):
            raise answer
        return answer if isinstance(answer, str) else json.dumps(answer)


def image_bytes(size=(3000, 1500), fmt="PNG", mode="RGB"):
    buffer = BytesIO()
    Image.new(mode, size, "white").save(buffer, format=fmt)
    return buffer.getvalue()


def pdf_bytes():
    return b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"


def write(tmp_path, name, data):
    path = tmp_path / name
    path.write_bytes(data)
    return path


def run(coro):
    return asyncio.run(coro)


# ------------------------------------------------------------ output shape


def test_returns_contract_extraction_with_raw_values_only(tmp_path):
    gemini = FakeGemini(GOOD_ANSWER)
    provider = ExtractionProvider(generate=gemini)
    result = run(provider.extract_document(files=[write(tmp_path, "a.png", image_bytes())], procedure=PROCEDURE))

    assert set(result) == {
        "document_type", "readable", "unreadable_reason", "name_on_document_raw", "issue_date_raw",
        "expiry_date_raw", "issuing_authority", "fields", "handwritten", "confidence",
    }
    assert "issue_date_iso" not in result and "expiry_date_iso" not in result
    assert result["name_on_document_raw"] == "Fatma Benali"  # never corrected to "Fatima"
    assert result["issue_date_raw"] == "15/03/2019"  # dates stay exactly as written
    assert result["expiry_date_raw"] == "15 mars 2024"


def test_output_is_accepted_by_backend_schema(tmp_path):
    schema = pytest.importorskip("app.schemas.extraction")
    provider = ExtractionProvider(generate=FakeGemini(GOOD_ANSWER))
    result = run(provider.extract_document(files=[write(tmp_path, "a.png", image_bytes())], procedure=PROCEDURE))
    schema.ExtractionSchema.model_validate(result)


def test_unknown_document_type_becomes_other_and_unknown_field_key_becomes_other(tmp_path):
    answer = dict(GOOD_ANSWER, document_type="passport",
                  fields=[{"key": "favourite_colour", "value": "bleu"}])
    provider = ExtractionProvider(generate=FakeGemini(answer))
    result = run(provider.extract_document(files=[write(tmp_path, "a.png", image_bytes())], procedure=PROCEDURE))
    assert result["document_type"] == "other"
    assert result["fields"] == [{"key": "other", "value": "bleu"}]


def test_unreadable_document_is_passed_through(tmp_path):
    answer = {
        "document_type": "unknown", "readable": False, "unreadable_reason": "photo floue",
        "name_on_document_raw": None, "issue_date_raw": None, "expiry_date_raw": None,
        "issuing_authority": None, "fields": [], "handwritten": False, "confidence": "low",
    }
    provider = ExtractionProvider(generate=FakeGemini(answer))
    result = run(provider.extract_document(files=[write(tmp_path, "a.png", image_bytes())], procedure=PROCEDURE))
    assert result["readable"] is False
    assert result["document_type"] == "unknown"
    assert result["unreadable_reason"] == "photo floue"


# ------------------------------------------------------------ privacy


def test_id_numbers_are_masked(tmp_path):
    provider = ExtractionProvider(generate=FakeGemini(GOOD_ANSWER))
    result = run(provider.extract_document(files=[write(tmp_path, "a.png", image_bytes())], procedure=PROCEDURE))
    values = [field["value"] for field in result["fields"]]
    assert "109876543210987654" not in json.dumps(result)
    assert REDACTED in values


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("NIN 109876543210987654", f"NIN {REDACTED}"),
        ("1234 5678 9012", REDACTED),
        ("١٢٣٤٥٦٧٨٩٠", REDACTED),  # Arabic-Indic digits
        ("15/03/2019", "15/03/2019"),
        ("15-03-2019", "15-03-2019"),
        ("15 03 2019", "15 03 2019"),
        ("Fatma Benali", "Fatma Benali"),
        ("1234567", "1234567"),
    ],
)
def test_mask_text(raw, expected):
    assert mask_text(raw) == expected


# ------------------------------------------------------------ files


def test_large_photo_is_resized_to_2000px_and_sent_as_jpeg():
    part = prepare_file(image_bytes(size=(4000, 3000)))
    assert part.mime_type == "image/jpeg"
    with Image.open(BytesIO(part.data)) as image:
        assert max(image.size) == 2000
        assert image.size == (2000, 1500)


def test_small_photo_and_transparent_png_are_not_enlarged():
    part = prepare_file(image_bytes(size=(800, 600), mode="RGBA"))
    with Image.open(BytesIO(part.data)) as image:
        assert image.size == (800, 600)


def test_pdf_is_sent_as_is():
    data = pdf_bytes()
    part = prepare_file(data)
    assert part.mime_type == "application/pdf"
    assert part.data == data


def test_unsupported_file_is_rejected(tmp_path):
    provider = ExtractionProvider(generate=FakeGemini(GOOD_ANSWER))
    with pytest.raises(ValueError):
        run(provider.extract_document(files=[write(tmp_path, "a.txt", b"hello")], procedure=PROCEDURE))


def test_all_pages_go_in_one_call_with_procedure_in_prompt(tmp_path):
    gemini = FakeGemini(GOOD_ANSWER)
    provider = ExtractionProvider(generate=gemini)
    files = [write(tmp_path, "p1.jpg", image_bytes(fmt="JPEG")), write(tmp_path, "p2.pdf", pdf_bytes())]
    run(provider.extract_document(files=files, procedure=PROCEDURE))

    assert len(gemini.calls) == 1
    call = gemini.calls[0]
    assert [part.mime_type for part in call["parts"]] == ["image/jpeg", "application/pdf"]
    assert '"national_id_card"' in call["prompt"] and '"birth_certificate"' in call["prompt"]
    assert '"full_name"' in call["prompt"] and '"birth_date"' in call["prompt"]
    assert "The 2 attached file(s)" in call["prompt"]
    assert call["schema"]["properties"]["document_type"]["enum"] == [
        "national_id_card", "birth_certificate", "other", "unknown"
    ]
    assert "issue_date_iso" not in call["schema"]["properties"]


def test_prompt_template_renders_without_requirements():
    prompt = build_prompt({"id": "empty", "requirements": []}, page_count=1)
    assert "{" not in prompt.replace("{}", "")


# ------------------------------------------------------------ cache


def test_same_files_are_not_analyzed_twice(tmp_path):
    gemini = FakeGemini(GOOD_ANSWER)
    provider = ExtractionProvider(generate=gemini)
    path = write(tmp_path, "a.png", image_bytes())
    first = run(provider.extract_document(files=[path], procedure=PROCEDURE))
    copy_path = write(tmp_path, "copy.png", path.read_bytes())  # same content, other name
    second = run(provider.extract_document(files=[copy_path], procedure=PROCEDURE))
    assert first == second
    assert len(gemini.calls) == 1


def test_cached_result_cannot_be_modified_by_caller(tmp_path):
    provider = ExtractionProvider(generate=FakeGemini(GOOD_ANSWER))
    path = write(tmp_path, "a.png", image_bytes())
    first = run(provider.extract_document(files=[path], procedure=PROCEDURE))
    first["fields"].clear()
    second = run(provider.extract_document(files=[path], procedure=PROCEDURE))
    assert second["fields"]


def test_different_files_or_page_order_are_analyzed_again(tmp_path):
    gemini = FakeGemini(GOOD_ANSWER)
    provider = ExtractionProvider(generate=gemini)
    a = write(tmp_path, "a.png", image_bytes(size=(100, 100)))
    b = write(tmp_path, "b.png", image_bytes(size=(200, 100)))
    run(provider.extract_document(files=[a, b], procedure=PROCEDURE))
    run(provider.extract_document(files=[b, a], procedure=PROCEDURE))
    assert len(gemini.calls) == 2


def test_cache_expires(tmp_path):
    gemini = FakeGemini(GOOD_ANSWER)
    provider = ExtractionProvider(generate=gemini, cache_ttl_hours=0)
    path = write(tmp_path, "a.png", image_bytes())
    run(provider.extract_document(files=[path], procedure=PROCEDURE))
    run(provider.extract_document(files=[path], procedure=PROCEDURE))
    assert len(gemini.calls) == 2


def test_concurrent_requests_for_same_files_make_one_call(tmp_path):
    gemini = FakeGemini(GOOD_ANSWER)
    provider = ExtractionProvider(generate=gemini)
    path = write(tmp_path, "a.png", image_bytes())

    async def both():
        return await asyncio.gather(
            provider.extract_document(files=[path], procedure=PROCEDURE),
            provider.extract_document(files=[path], procedure=PROCEDURE),
        )

    first, second = run(both())
    assert first == second
    assert len(gemini.calls) == 1


# ------------------------------------------------------------ errors


def test_invalid_json_is_retried_once_then_succeeds(tmp_path):
    gemini = FakeGemini("not json", GOOD_ANSWER)
    provider = ExtractionProvider(generate=gemini)
    result = run(provider.extract_document(files=[write(tmp_path, "a.png", image_bytes())], procedure=PROCEDURE))
    assert result["document_type"] == "national_id_card"
    assert len(gemini.calls) == 2


def test_invalid_json_twice_raises_validation_error(tmp_path):
    gemini = FakeGemini("not json", {"document_type": "x"})
    provider = ExtractionProvider(generate=gemini)
    with pytest.raises(ValidationError):
        run(provider.extract_document(files=[write(tmp_path, "a.png", image_bytes())], procedure=PROCEDURE))
    assert len(gemini.calls) == 2


def test_timeout_is_raised_as_timeout_error(tmp_path):
    provider = ExtractionProvider(generate=FakeGemini(TimeoutError("slow")))
    with pytest.raises(TimeoutError):
        run(provider.extract_document(files=[write(tmp_path, "a.png", image_bytes())], procedure=PROCEDURE))


def test_failed_call_is_not_cached(tmp_path):
    gemini = FakeGemini(TimeoutError("slow"), GOOD_ANSWER)
    provider = ExtractionProvider(generate=gemini)
    path = write(tmp_path, "a.png", image_bytes())
    with pytest.raises(TimeoutError):
        run(provider.extract_document(files=[path], procedure=PROCEDURE))
    assert run(provider.extract_document(files=[path], procedure=PROCEDURE))["readable"] is True


def test_missing_api_key_never_returns_a_fake_result(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    provider = ExtractionProvider()  # real Gemini call path
    with pytest.raises(ExtractionUnavailableError):
        run(provider.extract_document(files=[write(tmp_path, "a.png", image_bytes())], procedure=PROCEDURE))


def test_missing_model_name_is_reported(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setenv("GEMINI_MODEL", "")
    with pytest.raises(ExtractionUnavailableError, match="GEMINI_MODEL"):
        run(extraction_gemini.generate_json("p", [], {}))


def test_gemini_timeout_is_converted(monkeypatch):
    """The real call path converts a slow answer into TimeoutError (504 ai_timeout)."""
    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")
    from google import genai

    class SlowModels:
        async def generate_content(self, **kwargs):
            await asyncio.sleep(5)

    class FakeClient:
        def __init__(self, api_key):
            self.aio = type("Aio", (), {"models": SlowModels()})()

    monkeypatch.setattr(genai, "Client", FakeClient)
    with pytest.raises(TimeoutError):
        run(extraction_gemini.generate_json("p", [], {}, timeout_s=0.05))


def test_gemini_429_is_retried_once(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")
    monkeypatch.setattr(extraction_gemini, "RETRY_BACKOFF_S", 0)
    from google import genai

    class Busy(Exception):
        code = 429

    calls = []

    class Models:
        async def generate_content(self, **kwargs):
            calls.append(kwargs)
            if len(calls) == 1:
                raise Busy()
            return type("Response", (), {"text": "{}"})()

    class FakeClient:
        def __init__(self, api_key):
            self.aio = type("Aio", (), {"models": Models()})()

    monkeypatch.setattr(genai, "Client", FakeClient)
    assert run(extraction_gemini.generate_json("p", [], {})) == "{}"
    assert len(calls) == 2


# ------------------------------------------------------------ demo recordings


def test_demo_provider_replays_recorded_extraction(tmp_path):
    page = write(tmp_path, "page1.png", image_bytes())
    responses = tmp_path / "responses"
    responses.mkdir()
    recorded = dict(GOOD_ANSWER, fields=[{"key": "full_name", "value": "Fatma Benali"}])
    (responses / "demo-id-card.json").write_text(json.dumps({
        "kind": "document_extraction",
        "demo_document_id": "demo-id-card",
        "procedure_id": PROCEDURE["id"],
        "model": "recorded-model",
        "recorded_at": "2026-12-11T10:00:00+00:00",
        "file_sha256": file_hashes([page.read_bytes()]),
        "extraction": recorded,
    }), encoding="utf-8")
    (responses / "demo-q-darija.json").write_text(json.dumps({"answer": "assistant answer"}), encoding="utf-8")

    provider = DemoExtractionProvider(responses_dir=responses)
    assert run(provider.extract_document(files=[page], procedure=PROCEDURE)) == recorded


def test_demo_provider_refuses_unknown_files(tmp_path):
    provider = DemoExtractionProvider(responses_dir=tmp_path / "missing")
    with pytest.raises(DemoRecordingMissingError):
        run(provider.extract_document(files=[write(tmp_path, "a.png", image_bytes())], procedure=PROCEDURE))


def test_record_script_saves_model_date_and_hashes(tmp_path, monkeypatch):
    from scripts import demo_record_documents as script

    monkeypatch.setenv("GEMINI_MODEL", "test-model")
    documents = tmp_path / "documents" / "demo-id-card"
    documents.mkdir(parents=True)
    write(documents, "1.png", image_bytes())
    procedures = tmp_path / "procedures"
    procedures.mkdir()
    (procedures / f"{PROCEDURE['id']}.json").write_text(json.dumps(PROCEDURE), encoding="utf-8")
    responses = tmp_path / "responses"

    code = run(script.record(PROCEDURE["id"], None, tmp_path / "documents", responses, procedures,
                             provider=ExtractionProvider(generate=FakeGemini(GOOD_ANSWER))))
    assert code == 0
    saved = json.loads((responses / "demo-id-card.json").read_text(encoding="utf-8"))
    assert saved["kind"] == "document_extraction"
    assert saved["model"] == "test-model"
    assert saved["recorded_at"]
    assert len(saved["file_sha256"]) == 1
    replayed = run(DemoExtractionProvider(responses).extract_document(
        files=[documents / "1.png"], procedure=PROCEDURE))
    assert replayed == saved["extraction"]


def test_eligibility_conditions_are_never_asked_to_the_model():
    procedure = {
        "id": "anae-test",
        "requirements": [
            {"id": "req-age", "document_type": "eligibility_condition", "required_fields": ["activity_name"]},
            {"id": "req-id", "document_type": "national_identity_card", "required_fields": ["full_name"]},
        ],
    }
    assert procedure_document_types(procedure) == ["national_identity_card"]
    prompt = build_prompt(procedure, page_count=1)
    assert "eligibility_condition" not in prompt
    assert "activity_name" not in prompt
