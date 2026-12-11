import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine, select

import app.api.auth as auth_api
import app.api.cases as cases_api
from app.api.auth import hash_password
from app.database import get_session
from app.main import app
from app.models.records import AuditLogRecord, CaseRecord, OfficerRecord


@pytest.fixture
def officer_api(tmp_path, monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def override_session():
        with Session(engine) as session:
            yield session

    procedure_dir = tmp_path / "procedures"
    procedure_dir.mkdir()
    procedure = {
        "id": "officer-test-procedure",
        "agency": "ANAE",
        "title": {"fr": "Test", "ar": "اختبار", "darija": "اختبار"},
        "summary": {"fr": "Test", "ar": "اختبار", "darija": "اختبار"},
        "requirements": [
            {
                "id": "req-one",
                "document_type": "birth_certificate",
                "label": {
                    "fr": "Acte de naissance",
                    "ar": "شهادة الميلاد",
                    "darija": "شهادة الميلاد",
                },
                "required": True,
                "must_not_be_expired": False,
                "required_fields": [],
                "source": None,
                "status": "to_verify",
                "verified_by": None,
            }
        ],
        "data_status": "to_verify",
        "updated_at": "2026-12-11T08:00:00Z",
    }
    (procedure_dir / "officer-test-procedure.json").write_text(
        json.dumps(procedure), encoding="utf-8"
    )
    monkeypatch.setattr(cases_api, "PROCEDURES_DIR", procedure_dir)
    monkeypatch.setattr(auth_api, "JWT_SECRET", "test-only-secret")
    app.dependency_overrides[get_session] = override_session
    with Session(engine) as session:
        session.add(
            OfficerRecord(
                id="officer-1",
                email="officer@example.test",
                password_hash=hash_password("strong-test-password"),
                name="Demo Officer",
                office="ANAE — demo office",
                created_at="2026-12-11T08:00:00Z",
            )
        )
        session.commit()
    client = TestClient(app)
    yield client, engine
    app.dependency_overrides.clear()
    engine.dispose()


def login(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "OFFICER@example.test", "password": "strong-test-password"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def create_case(client):
    response = client.post(
        "/api/v1/cases",
        json={
            "procedure_id": "officer-test-procedure",
            "citizen_name_latin": "Fatima Benali",
            "language": "fr",
        },
    )
    assert response.status_code == 201
    return response.json()


def test_officer_login_and_case_access_require_valid_jwt(officer_api):
    client, _ = officer_api
    case = create_case(client)
    assert client.get(f"/api/v1/officer/cases/{case['case_code']}").status_code == 401
    assert (
        client.get(
            f"/api/v1/officer/cases/{case['case_code']}",
            headers={"Authorization": f"Bearer {case['case_token']}"},
        ).status_code
        == 401
    )
    token = login(client)
    response = client.get(
        f"/api/v1/officer/cases/{case['case_code']}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["case"]["case_code"] == case["case_code"]
    assert response.json()["procedure"]["id"] == "officer-test-procedure"


def test_officer_missing_list_is_localized_without_fake_translation(officer_api):
    client, engine = officer_api
    case = create_case(client)
    token = login(client)
    viewed = client.get(
        f"/api/v1/officer/cases/{case['case_code']}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert viewed.status_code == 200
    response = client.post(
        f"/api/v1/officer/cases/{case['case_code']}/missing-list",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "items": [
                {"requirement_id": "req-one"},
                {"free_text_fr": "Présenter l’original."},
            ],
            "note_fr": "Merci de compléter le dossier.",
        },
    )
    assert response.status_code == 200
    result = response.json()
    assert result["items"][0]["label"]["ar"] == "شهادة الميلاد"
    # No AI here (demo mode): the French text is kept in every language, never a fake translation.
    assert result["items"][1]["label"]["ar"] == "Présenter l’original."
    assert result["note"]["fr"] == "Merci de compléter le dossier."
    assert result["note"]["ar"] == "Merci de compléter le dossier."
    assert result["note"]["darija"] == "Merci de compléter le dossier."
    with Session(engine) as session:
        record = session.get(CaseRecord, case["case_code"])
        assert record.status == "sent_back"
        assert json.loads(record.missing_list_json)["items"] == result["items"]
        actions = session.exec(
            select(AuditLogRecord).order_by(AuditLogRecord.action)
        ).all()
        assert {item.action for item in actions} == {
            "login",
            "case_viewed",
            "missing_list_sent",
        }


def test_officer_cannot_validate_incomplete_case(officer_api):
    client, _ = officer_api
    case = create_case(client)
    token = login(client)
    response = client.post(
        f"/api/v1/officer/cases/{case['case_code']}/validate",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "case_not_complete"


def test_officer_can_validate_complete_case_and_action_is_audited(officer_api):
    client, engine = officer_api
    case = create_case(client)
    with Session(engine) as session:
        record = session.get(CaseRecord, case["case_code"])
        record.status = "complete"
        record.verdict_json = json.dumps({"complete": True, "can_issue_qr": True})
        session.add(record)
        session.commit()
    token = login(client)
    response = client.post(
        f"/api/v1/officer/cases/{case['case_code']}/validate",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "validated"
    with Session(engine) as session:
        actions = session.exec(select(AuditLogRecord)).all()
        assert any(item.action == "case_validated" for item in actions)


def test_officer_cannot_validate_case_after_sending_it_back(officer_api):
    client, engine = officer_api
    case = create_case(client)
    with Session(engine) as session:
        record = session.get(CaseRecord, case["case_code"])
        record.status = "sent_back"
        record.verdict_json = json.dumps({"complete": True, "can_issue_qr": True})
        session.add(record)
        session.commit()
    token = login(client)
    response = client.post(
        f"/api/v1/officer/cases/{case['case_code']}/validate",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 409
