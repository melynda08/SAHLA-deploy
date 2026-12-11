import json
from io import BytesIO

import app.storage as storage
import pytest
from app.api import cases as cases_api
from app.database import get_session
from app.main import app
from app.models.records import CaseRecord
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine


@pytest.fixture
def api(tmp_path, monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def override_session():
        with Session(engine) as session:
            yield session

    monkeypatch.setattr(cases_api, "PROCEDURES_DIR", tmp_path / "procedures")
    monkeypatch.setattr(storage, "STORAGE_DIR", tmp_path / "private-storage")
    (tmp_path / "procedures").mkdir()
    (tmp_path / "procedures" / "test-procedure.json").write_text(
        json.dumps(
            {
                "id": "test-procedure",
                "requirements": [
                    {
                        "id": "req-one",
                        "document_type": "birth_certificate",
                        "required": True,
                        "must_not_be_expired": False,
                        "required_fields": [],
                        "status": "verified",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    app.dependency_overrides[get_session] = override_session
    client = TestClient(app)
    yield client, engine
    app.dependency_overrides.clear()
    if hasattr(app.state, "extraction_provider"):
        del app.state.extraction_provider
    engine.dispose()


def create_case(client):
    response = client.post(
        "/api/v1/cases",
        json={
            "procedure_id": "test-procedure",
            "citizen_name_latin": "Fatima Benali",
            "citizen_name_arabic": "فاطمة بن علي",
            "language": "darija",
        },
    )
    assert response.status_code == 201
    return response.json()


def png_bytes():
    image = Image.new("RGB", (3, 3), "white")
    stream = BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def test_create_case_returns_token_once_and_persists_hash(api):
    client, engine = api
    payload = create_case(client)
    assert payload["case_code"].startswith("SAH-")
    assert len(payload["case_token"]) > 30
    assert payload["status"] == "draft"
    assert payload["verdict"] is None
    with Session(engine) as session:
        record = session.get(CaseRecord, payload["case_code"])
        assert record.token_hash != payload["case_token"]
        assert len(record.token_hash) == 64


def test_case_token_is_required_and_checked(api):
    client, _ = api
    payload = create_case(client)
    code = payload["case_code"]
    assert client.get(f"/api/v1/cases/{code}").status_code == 401
    assert client.get(f"/api/v1/cases/{code}", headers={"X-Case-Token": "wrong"}).status_code == 401
    response = client.get(f"/api/v1/cases/{code}", headers={"X-Case-Token": payload["case_token"]})
    assert response.status_code == 200
    assert "case_token" not in response.json()


def test_qr_is_rejected_until_verdict_allows_it(api):
    client, _ = api
    payload = create_case(client)
    response = client.post(
        f"/api/v1/cases/{payload['case_code']}/qr",
        headers={"X-Case-Token": payload["case_token"]},
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "case_not_complete"


def test_upload_accepts_valid_image_and_returns_contract_shape(api):
    client, _ = api
    payload = create_case(client)
    response = client.post(
        f"/api/v1/cases/{payload['case_code']}/documents",
        headers={"X-Case-Token": payload["case_token"]},
        files=[("files", ("scan.png", png_bytes(), "image/png"))],
    )
    assert response.status_code == 201
    document = response.json()
    assert document["status"] == "uploaded"
    assert document["extraction"] is None
    assert document["files"][0]["content_type"] == "image/png"
    assert document["files"][0]["pages"] is None


def test_upload_rejects_fake_image_header(api):
    client, _ = api
    payload = create_case(client)
    response = client.post(
        f"/api/v1/cases/{payload['case_code']}/documents",
        headers={"X-Case-Token": payload["case_token"]},
        files=[("files", ("fake.png", b"not actually a png", "image/png"))],
    )
    assert response.status_code == 415
    assert response.json()["error"]["code"] == "unsupported_file"


def test_upload_rejects_more_than_ten_files(api):
    client, _ = api
    payload = create_case(client)
    response = client.post(
        f"/api/v1/cases/{payload['case_code']}/documents",
        headers={"X-Case-Token": payload["case_token"]},
        files=[("files", (f"scan-{i}.png", png_bytes(), "image/png")) for i in range(11)],
    )
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "too_many_files"


def test_delete_case_removes_database_record_and_private_files(api):
    client, engine = api
    payload = create_case(client)
    code = payload["case_code"]
    response = client.post(
        f"/api/v1/cases/{code}/documents",
        headers={"X-Case-Token": payload["case_token"]},
        files=[("files", ("scan.png", png_bytes(), "image/png"))],
    )
    assert response.status_code == 201
    storage_root = storage.STORAGE_DIR / code
    assert storage_root.exists()
    deleted = client.delete(f"/api/v1/cases/{code}", headers={"X-Case-Token": payload["case_token"]})
    assert deleted.status_code == 204
    assert not storage_root.exists()
    with Session(engine) as session:
        assert session.get(CaseRecord, code) is None


class FakeExtractionProvider:
    async def extract_document(self, *, files, procedure):
        assert files and procedure["id"] == "test-procedure"
        return {
            "document_type": "birth_certificate",
            "readable": True,
            "fields": [
                {"key": "full_name", "value": "Fatima Benali"},
                {"key": "nin", "value": "123456789012345678"},
            ],
            "name_on_document_raw": "Fatima Benali",
            "issue_date_raw": "15 janvuer 2025",
            "expiry_date_raw": "15 aout 2027",
            "issue_date_iso": "1900-01-01",  # Must be ignored; backend computes ISO.
            "confidence": "high",
            "handwritten": False,
        }


def test_analyze_document_computes_dates_and_recomputes_verdict(api, monkeypatch):
    client, _ = api
    monkeypatch.setattr(cases_api, "DEMO_MODE", False)
    payload = create_case(client)
    code = payload["case_code"]
    token = payload["case_token"]
    uploaded = client.post(
        f"/api/v1/cases/{code}/documents",
        headers={"X-Case-Token": token},
        files=[("files", ("scan.png", png_bytes(), "image/png"))],
    )
    document_id = uploaded.json()["id"]
    client.app.state.extraction_provider = FakeExtractionProvider()

    analyzed = client.post(
        f"/api/v1/cases/{code}/documents/{document_id}/analyze",
        headers={"X-Case-Token": token},
    )
    assert analyzed.status_code == 200
    extraction = analyzed.json()["extraction"]
    assert extraction["issue_date_iso"] == "2025-01-15"
    assert extraction["expiry_date_iso"] == "2027-08-15"
    assert extraction["fields"][1]["value"] == "[REDACTED]"

    case = client.get(f"/api/v1/cases/{code}", headers={"X-Case-Token": token}).json()
    assert case["status"] == "complete"
    assert case["verdict"]["can_issue_qr"] is True
    qr = client.post(f"/api/v1/cases/{code}/qr", headers={"X-Case-Token": token})
    assert qr.status_code == 200
    assert qr.json()["payload"] == f"SAHLA:{code}"
    assert "Fatima" not in qr.json()["payload"]


def test_demo_mode_rejects_live_analysis_for_user_upload(api, monkeypatch):
    client, _ = api
    monkeypatch.setattr(cases_api, "DEMO_MODE", True)
    payload = create_case(client)
    code = payload["case_code"]
    token = payload["case_token"]
    uploaded = client.post(
        f"/api/v1/cases/{code}/documents",
        headers={"X-Case-Token": token},
        files=[("files", ("scan.png", png_bytes(), "image/png"))],
    )
    document_id = uploaded.json()["id"]
    response = client.post(
        f"/api/v1/cases/{code}/documents/{document_id}/analyze",
        headers={"X-Case-Token": token},
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "demo_mode_live_unavailable"


def test_expired_case_is_purged_on_access(api):
    client, engine = api
    payload = create_case(client)
    code = payload["case_code"]
    with Session(engine) as session:
        record = session.get(CaseRecord, code)
        record.expires_at = "2020-01-01T00:00:00Z"
        session.add(record)
        session.commit()
    response = client.get(
        f"/api/v1/cases/{code}",
        headers={"X-Case-Token": payload["case_token"]},
    )
    assert response.status_code == 404
    with Session(engine) as session:
        assert session.get(CaseRecord, code) is None


def test_deleting_document_recomputes_verdict(api, monkeypatch):
    client, _ = api
    monkeypatch.setattr(cases_api, "DEMO_MODE", False)
    monkeypatch_provider = FakeExtractionProvider()
    payload = create_case(client)
    code = payload["case_code"]
    token = payload["case_token"]
    client.app.state.extraction_provider = monkeypatch_provider
    uploaded = client.post(
        f"/api/v1/cases/{code}/documents",
        headers={"X-Case-Token": token},
        files=[("files", ("scan.png", png_bytes(), "image/png"))],
    )
    document_id = uploaded.json()["id"]
    analyzed = client.post(
        f"/api/v1/cases/{code}/documents/{document_id}/analyze",
        headers={"X-Case-Token": token},
    )
    assert analyzed.status_code == 200
    deleted = client.delete(
        f"/api/v1/cases/{code}/documents/{document_id}",
        headers={"X-Case-Token": token},
    )
    assert deleted.status_code == 204
    case = client.get(f"/api/v1/cases/{code}", headers={"X-Case-Token": token}).json()
    assert case["status"] == "draft"
    assert case["verdict"]["items"][0]["result"] == "missing"
    assert case["verdict"]["can_issue_qr"] is False


def test_invalid_extraction_response_is_rejected_not_scored(api, monkeypatch):
    client, _ = api
    monkeypatch.setattr(cases_api, "DEMO_MODE", False)
    payload = create_case(client)
    code = payload["case_code"]
    token = payload["case_token"]
    uploaded = client.post(
        f"/api/v1/cases/{code}/documents",
        headers={"X-Case-Token": token},
        files=[("files", ("scan.png", png_bytes(), "image/png"))],
    )
    document_id = uploaded.json()["id"]

    class InvalidProvider:
        async def extract_document(self, *, files, procedure):
            return {"document_type": "birth_certificate", "readable": True}

    client.app.state.extraction_provider = InvalidProvider()
    response = client.post(
        f"/api/v1/cases/{code}/documents/{document_id}/analyze",
        headers={"X-Case-Token": token},
    )
    assert response.status_code == 502
    assert response.json()["error"]["code"] == "ai_invalid_response"


def test_live_mode_without_extraction_provider_returns_ai_unavailable(api, monkeypatch):
    client, _ = api
    monkeypatch.setattr(cases_api, "DEMO_MODE", False)
    payload = create_case(client)
    code = payload["case_code"]
    token = payload["case_token"]
    uploaded = client.post(
        f"/api/v1/cases/{code}/documents",
        headers={"X-Case-Token": token},
        files=[("files", ("scan.png", png_bytes(), "image/png"))],
    )
    response = client.post(
        f"/api/v1/cases/{code}/documents/{uploaded.json()['id']}/analyze",
        headers={"X-Case-Token": token},
    )
    assert response.status_code == 502
    assert response.json()["error"]["code"] == "ai_unavailable"


def test_health_endpoint_matches_contract(api):
    client, _ = api
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert isinstance(response.json()["demo_mode"], bool)
    assert response.json()["version"] == "1.0.1"


def test_case_routes_are_registered_in_api_schema(api):
    client, _ = api
    paths = client.get("/openapi.json").json()["paths"]
    assert "/api/v1/cases" in paths
    assert "/api/v1/cases/{case_code}" in paths
    assert "/api/v1/cases/{case_code}/documents" in paths
    assert "/api/v1/cases/{case_code}/documents/{document_id}/analyze" in paths
    assert "/api/v1/cases/{case_code}/qr" in paths
