"""Integration: the real analyze route (Persons 1/4) with the real ExtractionProvider (Person 3).

Only the Gemini call is replaced by a fake. Skipped when the backend API is not in this checkout.
"""

import json

import pytest

pytest.importorskip("app.api.cases")
pytest.importorskip("app.main")

from app.ai.extract_document import ExtractionProvider  # noqa: E402
from app.api import cases as cases_api  # noqa: E402
from tests.test_cases_api import api, create_case, png_bytes  # noqa: E402,F401
from tests.test_extract_document import FakeGemini  # noqa: E402

ANSWER = {
    "document_type": "birth_certificate",
    "readable": True,
    "unreadable_reason": None,
    "name_on_document_raw": "Fatma Benali",
    "issue_date_raw": "15 janvier 2025",
    "expiry_date_raw": None,
    "issuing_authority": "Commune fictive",
    "fields": [{"key": "national_id_number", "value": "109876543210987654"}],
    "handwritten": False,
    "confidence": "high",
}


def _upload(client):
    payload = create_case(client)
    code, token = payload["case_code"], payload["case_token"]
    uploaded = client.post(
        f"/api/v1/cases/{code}/documents",
        headers={"X-Case-Token": token},
        files=[("files", ("scan.png", png_bytes(), "image/png"))],
    )
    assert uploaded.status_code in (200, 201), uploaded.text
    return code, token, uploaded.json()["id"]


def test_analyze_route_with_extraction_provider(api, monkeypatch):  # noqa: F811
    client, _ = api
    monkeypatch.setattr(cases_api, "DEMO_MODE", False)
    code, token, document_id = _upload(client)
    gemini = FakeGemini(ANSWER)
    client.app.state.extraction_provider = ExtractionProvider(generate=gemini)

    response = client.post(f"/api/v1/cases/{code}/documents/{document_id}/analyze",
                           headers={"X-Case-Token": token})

    assert response.status_code == 200, response.text
    extraction = response.json()["extraction"]
    assert extraction["document_type"] == "birth_certificate"
    assert extraction["name_on_document_raw"] == "Fatma Benali"
    assert extraction["issue_date_iso"] == "2025-01-15"  # computed by Person 4's dates.py
    assert "109876543210987654" not in json.dumps(extraction)
    assert len(gemini.calls) == 1


def test_analyze_route_maps_timeout_to_504(api, monkeypatch):  # noqa: F811
    client, _ = api
    monkeypatch.setattr(cases_api, "DEMO_MODE", False)
    code, token, document_id = _upload(client)
    client.app.state.extraction_provider = ExtractionProvider(generate=FakeGemini(TimeoutError("slow")))

    response = client.post(f"/api/v1/cases/{code}/documents/{document_id}/analyze",
                           headers={"X-Case-Token": token})
    assert response.status_code == 504
    assert response.json()["error"]["code"] == "ai_timeout"


def test_analyze_route_maps_invalid_answer_to_502(api, monkeypatch):  # noqa: F811
    client, _ = api
    monkeypatch.setattr(cases_api, "DEMO_MODE", False)
    code, token, document_id = _upload(client)
    client.app.state.extraction_provider = ExtractionProvider(generate=FakeGemini("not json"))

    response = client.post(f"/api/v1/cases/{code}/documents/{document_id}/analyze",
                           headers={"X-Case-Token": token})
    assert response.status_code == 502
    assert response.json()["error"]["code"] == "ai_invalid_response"
