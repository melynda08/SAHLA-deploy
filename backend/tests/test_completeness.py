from datetime import date

import pytest

from app.rules.completeness import compute_verdict, evaluate_requirement

BASE_REQUIREMENT = {
    "id": "req-birth-certificate",
    "document_type": "birth_certificate",
    "required": True,
    "must_not_be_expired": False,
    "max_age_days": None,
    "required_fields": ["full_name"],
    "status": "verified",
}


def make_document(extraction, document_id="doc-1", status="done"):
    return {"id": document_id, "status": status, "extraction": extraction}


def make_extraction(**overrides):
    data = {
        "document_type": "birth_certificate",
        "readable": True,
        "fields": [{"key": "full_name", "value": "Fatima Ben Ali"}],
        "confidence": "high",
        "handwritten": False,
        "name_on_document_raw": "Fatima Ben Ali",
        "issue_date_raw": "01/01/2026",
        "issue_date_iso": "2026-01-01",
        "expiry_date_raw": None,
        "expiry_date_iso": None,
    }
    data.update(overrides)
    return data


def test_missing_required_document_is_blocking():
    item = evaluate_requirement(BASE_REQUIREMENT, [])
    assert item["result"] == "missing"


def test_missing_optional_document_is_not_blocking():
    requirement = {**BASE_REQUIREMENT, "required": False}
    assert evaluate_requirement(requirement, [])["result"] == "ok"


def test_exact_document_is_ok():
    item = evaluate_requirement(
        BASE_REQUIREMENT,
        [make_document(make_extraction())],
        citizen_name_latin="Fatima Ben Ali",
    )
    assert item["result"] == "ok"
    assert item["reasons"] == []


def test_known_name_variant_needs_human_check_but_does_not_block_case():
    extraction = make_extraction(name_on_document_raw="Fatma Benali")
    verdict = compute_verdict(
        [BASE_REQUIREMENT],
        [make_document(extraction)],
        citizen_name_latin="Fatima Ben Ali",
        today=date(2026, 12, 11),
    )
    assert verdict["items"][0]["result"] == "needs_human_check"
    assert verdict["items"][0]["reasons"] == ["name_variant"]
    assert verdict["complete"] is True
    assert verdict["can_issue_qr"] is True


def test_different_name_needs_human_check_but_does_not_block_case():
    extraction = make_extraction(name_on_document_raw="Amina Kaci")
    item = evaluate_requirement(
        BASE_REQUIREMENT,
        [make_document(extraction)],
        citizen_name_latin="Fatima Ben Ali",
    )
    assert item["result"] == "needs_human_check"
    assert "name_mismatch" in item["reasons"]


def test_unreadable_document_is_blocking():
    extraction = make_extraction(readable=False)
    item = evaluate_requirement(BASE_REQUIREMENT, [make_document(extraction)])
    assert item["result"] == "unreadable"


def test_low_confidence_needs_human_check():
    extraction = make_extraction(confidence="low")
    item = evaluate_requirement(BASE_REQUIREMENT, [make_document(extraction)])
    assert item["result"] == "needs_human_check"
    assert "low_confidence" in item["reasons"]


def test_missing_required_field_needs_human_check():
    extraction = make_extraction(fields=[], name_on_document_raw=None)
    item = evaluate_requirement(BASE_REQUIREMENT, [make_document(extraction)])
    assert item["result"] == "needs_human_check"
    assert "required_field_missing" in item["reasons"]


def test_expired_document_blocks_case():
    requirement = {**BASE_REQUIREMENT, "must_not_be_expired": True}
    extraction = make_extraction(expiry_date_iso="2026-12-10")
    item = evaluate_requirement(
        requirement, [make_document(extraction)], today=date(2026, 12, 11)
    )
    assert item["result"] == "expired"


def test_expiry_today_is_valid():
    requirement = {**BASE_REQUIREMENT, "must_not_be_expired": True}
    extraction = make_extraction(expiry_date_iso="2026-12-11")
    item = evaluate_requirement(
        requirement, [make_document(extraction)], today=date(2026, 12, 11)
    )
    assert item["result"] == "ok"


def test_unparseable_required_expiry_needs_human_check():
    requirement = {**BASE_REQUIREMENT, "must_not_be_expired": True}
    extraction = make_extraction(expiry_date_raw="date illisible", expiry_date_iso=None)
    item = evaluate_requirement(
        requirement, [make_document(extraction)], today=date(2026, 12, 11)
    )
    assert item["result"] == "needs_human_check"
    assert "date_unparseable" in item["reasons"]


def test_too_old_document_blocks_case():
    requirement = {**BASE_REQUIREMENT, "max_age_days": 90}
    extraction = make_extraction(issue_date_iso="2026-08-01")
    item = evaluate_requirement(
        requirement, [make_document(extraction)], today=date(2026, 12, 11)
    )
    assert item["result"] == "too_old"


def test_exact_max_age_boundary_is_valid():
    requirement = {**BASE_REQUIREMENT, "max_age_days": 90}
    extraction = make_extraction(issue_date_iso="2026-09-12")
    item = evaluate_requirement(
        requirement, [make_document(extraction)], today=date(2026, 12, 11)
    )
    assert item["result"] == "ok"


def test_future_issue_date_needs_human_check():
    requirement = {**BASE_REQUIREMENT, "max_age_days": 90}
    extraction = make_extraction(issue_date_iso=None, issue_date_raw="12/12/2026")
    item = evaluate_requirement(
        requirement, [make_document(extraction)], today=date(2026, 12, 11)
    )
    assert item["result"] == "needs_human_check"
    assert "date_unparseable" in item["reasons"]


def test_to_verify_requirement_is_nonblocking():
    requirement = {**BASE_REQUIREMENT, "status": "to_verify"}
    verdict = compute_verdict([requirement], [make_document(make_extraction())])
    assert verdict["items"][0]["result"] == "needs_human_check"
    assert "requirement_to_verify" in verdict["items"][0]["reasons"]
    assert verdict["complete"] is True


def test_eligibility_condition_is_checked_at_counter_and_never_blocks():
    condition = {
        **BASE_REQUIREMENT,
        "id": "req-legal-working-age",
        "document_type": "eligibility_condition",
        "required": True,
        "status": "verified",
    }
    verdict = compute_verdict([condition], [])
    item = verdict["items"][0]
    assert item["result"] == "needs_human_check"
    assert item["reasons"] == ["checked_at_counter"]
    assert item["document_ids"] == []
    assert "guichet" in item["message"]["fr"]
    assert verdict["complete"] is True
    assert verdict["can_issue_qr"] is True


def test_unverified_eligibility_condition_says_so():
    condition = {
        **BASE_REQUIREMENT,
        "document_type": "eligibility_condition",
        "status": "to_verify",
    }
    item = evaluate_requirement(condition, [])
    assert item["reasons"] == ["checked_at_counter", "requirement_to_verify"]


def test_pending_documents_prevent_qr():
    pending = {"id": "doc-pending", "status": "analyzing", "extraction": None}
    verdict = compute_verdict(
        [BASE_REQUIREMENT], [make_document(make_extraction()), pending]
    )
    assert verdict["pending_documents"] == 1
    assert verdict["complete"] is False
    assert verdict["can_issue_qr"] is False


def test_localized_message_has_required_languages():
    item = evaluate_requirement(BASE_REQUIREMENT, [])
    assert item["message"]["fr"]
    assert item["message"]["ar"]
    assert item["message"]["darija"]


@pytest.mark.parametrize(
    ("requirement", "documents"),
    [
        (BASE_REQUIREMENT, []),
        (
            {**BASE_REQUIREMENT, "must_not_be_expired": True},
            [make_document(make_extraction(expiry_date_iso="2026-12-10"))],
        ),
        (
            {**BASE_REQUIREMENT, "max_age_days": 90},
            [make_document(make_extraction(issue_date_iso="2026-08-01"))],
        ),
        (
            BASE_REQUIREMENT,
            [make_document(make_extraction(readable=False))],
        ),
    ],
)
def test_blocking_results_make_case_incomplete(requirement, documents):
    verdict = compute_verdict([requirement], documents, today=date(2026, 12, 11))
    assert verdict["complete"] is False
    assert verdict["can_issue_qr"] is False
