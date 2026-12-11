"""Pure, deterministic dossier validation. No network, database, or AI calls."""

from datetime import UTC, date, datetime
from typing import Any

from app.rules.dates import parse_date, parse_issue_date
from app.rules.messages import localized_message
from app.rules.names import compare_names

BLOCKING_RESULTS = {"missing", "expired", "too_old", "unreadable"}
# A condition (age, nationality, eligible activity...) is not a document: no upload can satisfy it.
# SAHLA never decides eligibility, so the officer checks it at the counter. Never blocking.
ELIGIBILITY_CONDITION = "eligibility_condition"
PENDING_STATUSES = {"uploaded", "analyzing"}


def _as_date(value: Any) -> date | None:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            return parse_date(value)
    return None


def _field_values(extraction: dict[str, Any]) -> dict[str, str]:
    fields = extraction.get("fields") or []
    if isinstance(fields, dict):
        return {
            str(key): str(value).strip()
            for key, value in fields.items()
            if value is not None
        }
    return {
        str(item.get("key")): str(item.get("value")).strip()
        for item in fields
        if isinstance(item, dict)
        and item.get("key") is not None
        and item.get("value") not in (None, "")
    }


def _verdict_item(
    requirement_id: str, result: str, reasons: list[str], document_ids: list[str]
) -> dict[str, Any]:
    return {
        "requirement_id": requirement_id,
        "result": result,
        "reasons": list(dict.fromkeys(reasons)),
        "document_ids": document_ids,
        "message": localized_message(result, reasons),
    }


def evaluate_requirement(
    requirement: dict[str, Any],
    documents: list[dict[str, Any]],
    *,
    citizen_name_latin: str | None = None,
    citizen_name_arabic: str | None = None,
    today: date | None = None,
) -> dict[str, Any]:
    """Evaluate one requirement using the same statuses/reason codes as OpenAPI."""
    requirement_id = str(requirement["id"])
    if requirement.get("document_type") == ELIGIBILITY_CONDITION:
        reasons = ["checked_at_counter"]
        if requirement.get("status") == "to_verify":
            reasons.append("requirement_to_verify")
        return _verdict_item(requirement_id, "needs_human_check", reasons, [])

    matching = [
        doc
        for doc in documents
        if (doc.get("extraction") or {}).get("document_type")
        == requirement.get("document_type")
    ]
    if not matching:
        result = "missing" if requirement.get("required", True) else "ok"
        return _verdict_item(requirement_id, result, [], [])

    # Prefer an analyzed document. If all matching documents are pending, the verdict is pending upstream.
    analyzed = [doc for doc in matching if doc.get("extraction") is not None]
    if not analyzed:
        return _verdict_item(
            requirement_id,
            "missing",
            [],
            [str(doc["id"]) for doc in matching if doc.get("id")],
        )

    reasons: list[str] = []
    document_ids = [str(doc["id"]) for doc in analyzed if doc.get("id")]
    primary_result = "ok"

    for document in analyzed:
        extraction = document.get("extraction") or {}
        if not extraction.get("readable", False):
            primary_result = "unreadable"
            break

        fields = _field_values(extraction)
        raw_fallbacks = {
            "issue_date": extraction.get("issue_date_raw"),
            "expiry_date": extraction.get("expiry_date_raw"),
            "full_name": extraction.get("name_on_document_raw"),
        }
        for key, value in raw_fallbacks.items():
            if not fields.get(key) and value:
                fields[key] = str(value).strip()
        required_fields = requirement.get("required_fields") or []
        if any(not fields.get(key) for key in required_fields):
            reasons.append("required_field_missing")

        if requirement.get("must_not_be_expired"):
            expiry = _as_date(extraction.get("expiry_date_iso"))
            if expiry is None and extraction.get("expiry_date_raw"):
                expiry = parse_date(extraction["expiry_date_raw"])
            if expiry is not None and expiry < (today or date.today()):
                primary_result = "expired"
                break
            if expiry is None:
                reasons.append("date_unparseable")

        max_age_days = requirement.get("max_age_days")
        if max_age_days is not None:
            issue = _as_date(extraction.get("issue_date_iso"))
            if issue is None and extraction.get("issue_date_raw"):
                issue = parse_issue_date(extraction["issue_date_raw"], today=today)
            elif issue is not None and issue > (today or date.today()):
                issue = None
            if issue is not None and ((today or date.today()) - issue).days > int(
                max_age_days
            ):
                primary_result = "too_old"
                break
            if issue is None:
                reasons.append("date_unparseable")

        if extraction.get("confidence") == "low":
            reasons.append("low_confidence")

        name_reason = compare_names(
            extraction.get("name_on_document_raw"),
            citizen_name_latin,
            citizen_name_arabic,
        )
        if name_reason:
            reasons.append(name_reason)

    if primary_result in BLOCKING_RESULTS:
        return _verdict_item(requirement_id, primary_result, reasons, document_ids)
    if requirement.get("status") == "to_verify":
        reasons.append("requirement_to_verify")
    result = "needs_human_check" if reasons else "ok"
    return _verdict_item(requirement_id, result, reasons, document_ids)


def compute_verdict(
    requirements: list[dict[str, Any]],
    documents: list[dict[str, Any]],
    *,
    citizen_name_latin: str | None = None,
    citizen_name_arabic: str | None = None,
    today: date | None = None,
    computed_at: str | None = None,
) -> dict[str, Any]:
    """Compute all requirement verdicts and the QR eligibility flag."""
    pending_documents = sum(
        1 for doc in documents if doc.get("status") in PENDING_STATUSES
    )
    items = [
        evaluate_requirement(
            requirement,
            documents,
            citizen_name_latin=citizen_name_latin,
            citizen_name_arabic=citizen_name_arabic,
            today=today,
        )
        for requirement in requirements
    ]
    required_by_id = {
        str(requirement["id"]): requirement.get("required", True)
        for requirement in requirements
    }
    complete = pending_documents == 0 and all(
        item["result"] not in BLOCKING_RESULTS
        or not required_by_id[item["requirement_id"]]
        for item in items
    )
    return {
        "complete": complete,
        "can_issue_qr": complete,
        "items": items,
        "computed_at": computed_at
        or datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "pending_documents": pending_documents,
    }
