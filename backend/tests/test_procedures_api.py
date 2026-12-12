import json

from fastapi.testclient import TestClient

import app.api.procedures as procedures_api
from app.main import app


def procedure_data(**overrides):
    value = {
        "id": "auto-entrepreneur-test",
        "agency": "ANAE",
        "title": {"fr": "Inscription", "ar": "التسجيل", "darija": "التسجيل"},
        "summary": {"fr": "Résumé", "ar": "ملخص", "darija": "ملخص"},
        "requirements": [
            {
                "id": "req-birth",
                "document_type": "birth_certificate",
                "label": {"fr": "Acte de naissance", "ar": "شهادة الميلاد"},
                "required": True,
                "must_not_be_expired": False,
                "required_fields": ["full_name"],
                "source": {
                    "title": "Source officielle",
                    "url": "https://example.com/source",
                    "consulted_on": "2026-12-11",
                },
                "status": "verified",
                "verified_by": "team-member",
            }
        ],
        "data_status": "verified",
        "updated_at": "2026-12-11T08:00:00Z",
    }
    value.update(overrides)
    return value


def test_procedures_endpoints_return_contract_shapes(tmp_path, monkeypatch):
    monkeypatch.setattr(procedures_api, "PROCEDURES_DIR", tmp_path)
    (tmp_path / "auto-entrepreneur-test.json").write_text(
        json.dumps(procedure_data()), encoding="utf-8"
    )
    client = TestClient(app)

    listed = client.get("/api/v1/procedures")
    assert listed.status_code == 200
    assert listed.json() == [
        {
            "id": "auto-entrepreneur-test",
            "agency": "ANAE",
            "title": procedure_data()["title"],
            "data_status": "verified",
        }
    ]
    detail = client.get("/api/v1/procedures/auto-entrepreneur-test")
    assert detail.status_code == 200
    assert (
        detail.json()["requirements"][0]["source"]["url"]
        == "https://example.com/source"
    )


def test_unverified_requirement_is_never_exposed_as_verified(tmp_path, monkeypatch):
    monkeypatch.setattr(procedures_api, "PROCEDURES_DIR", tmp_path)
    value = procedure_data()
    value["requirements"][0]["source"] = None
    value["requirements"][0]["verified_by"] = None
    (tmp_path / "auto-entrepreneur-test.json").write_text(
        json.dumps(value), encoding="utf-8"
    )
    client = TestClient(app)

    result = client.get("/api/v1/procedures/auto-entrepreneur-test").json()
    assert result["requirements"][0]["status"] == "to_verify"
    assert result["data_status"] == "to_verify"


def test_duplicate_requirement_ids_make_procedure_unavailable(tmp_path, monkeypatch):
    monkeypatch.setattr(procedures_api, "PROCEDURES_DIR", tmp_path)
    value = procedure_data()
    value["requirements"].append(dict(value["requirements"][0]))
    (tmp_path / "auto-entrepreneur-test.json").write_text(
        json.dumps(value), encoding="utf-8"
    )
    client = TestClient(app)

    response = client.get("/api/v1/procedures/auto-entrepreneur-test")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_bundled_procedures_cite_a_source_for_every_verified_requirement():
    client = TestClient(app)
    response = client.get("/api/v1/procedures")
    assert response.status_code == 200
    procedures = response.json()
    assert {item["agency"] for item in procedures} == {"ANAE", "DGI", "CASNOS"}

    for summary in procedures:
        detail = client.get(f"/api/v1/procedures/{summary['id']}").json()
        statuses = {requirement["status"] for requirement in detail["requirements"]}
        if summary["data_status"] == "verified":
            assert statuses == {"verified"}
        for requirement in detail["requirements"]:
            if requirement["status"] == "verified":
                source = requirement["source"] or {}
                assert source.get("url") or source.get("reference")
                assert requirement["verified_by"]
