"""Officer review, missing-list and validation actions."""

import json
import logging
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.ai.gemini_client import GeminiInvalidResponse, GeminiTimeout, GeminiUnavailable
from app.ai.translate import translate_officer_note
from app.api.auth import get_current_officer
from app.api.cases import _case_payload, _error, _load_procedure, _purge_expired_cases
from app.database import get_session
from app.models.records import AuditLogRecord, CaseRecord, OfficerRecord
from app.schemas.cases import MissingListRequest

logger = logging.getLogger("sahla.api.officer")
router = APIRouter(prefix="/officer/cases", tags=["officer"])


def _audit(
    session: Session, officer: OfficerRecord, case_code: str, action: str
) -> None:
    session.add(
        AuditLogRecord(
            id=uuid.uuid4().hex,
            officer_id=officer.id,
            case_code=case_code,
            action=action,
            created_at=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        )
    )


def _find_case(case_code: str, session: Session):
    _purge_expired_cases(session)
    return session.get(CaseRecord, case_code)


@router.get("/{case_code}")
def officer_get_case(
    case_code: str,
    officer: OfficerRecord = Depends(get_current_officer),
    session: Session = Depends(get_session),
):
    case = _find_case(case_code, session)
    if case is None:
        return _error(404, "not_found", "Dossier introuvable.", "الملف غير موجود.")
    procedure = _load_procedure(case.procedure_id)
    if procedure is None:
        return _error(404, "not_found", "Procédure introuvable.", "الإجراء غير موجود.")
    _audit(session, officer, case_code, "case_viewed")
    session.commit()
    return {"case": _case_payload(case, session), "procedure": procedure}


@router.post("/{case_code}/missing-list")
async def officer_send_missing_list(
    case_code: str,
    payload: MissingListRequest,
    officer: OfficerRecord = Depends(get_current_officer),
    session: Session = Depends(get_session),
):
    case = _find_case(case_code, session)
    if case is None:
        return _error(404, "not_found", "Dossier introuvable.", "الملف غير موجود.")
    procedure = _load_procedure(case.procedure_id)
    if procedure is None:
        return _error(404, "not_found", "Procédure introuvable.", "الإجراء غير موجود.")

    requirements = {item["id"]: item for item in procedure.get("requirements", [])}
    missing_items = []
    for item in payload.items:
        if item.requirement_id:
            requirement = requirements.get(item.requirement_id)
            if requirement is None:
                return _error(
                    400, "validation_error", "Exigence inconnue.", "الشرط غير معروف."
                )
            label = requirement["label"]
            requirement_id = item.requirement_id
        elif item.free_text_fr and item.free_text_fr.strip():
            requirement_id = None
            french_label = item.free_text_fr.strip()
            try:
                label = await translate_officer_note(french_label, [])
            except (GeminiInvalidResponse, GeminiTimeout, GeminiUnavailable):
                logger.warning(
                    "Officer free-text label translation unavailable; keeping French only"
                )
                label = {"fr": french_label, "ar": "", "darija": None}
        else:
            return _error(
                400,
                "validation_error",
                "Chaque élément doit référencer une exigence ou un texte.",
                "يجب أن يشير كل عنصر إلى شرط أو نص.",
            )
        missing_items.append({"requirement_id": requirement_id, "label": label})

    note = None
    if payload.note_fr and payload.note_fr.strip():
        try:
            note = await translate_officer_note(
                payload.note_fr.strip(), [item["label"]["fr"] for item in missing_items]
            )
        except (GeminiInvalidResponse, GeminiTimeout, GeminiUnavailable):
            logger.warning("Officer note translation unavailable; keeping French only")
            note = {"fr": payload.note_fr.strip(), "ar": "", "darija": None}
    created_at = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    missing_list = {
        "items": missing_items,
        "note": note,
        "created_at": created_at,
        "created_by": officer.id,
    }
    case.missing_list_json = json.dumps(missing_list, ensure_ascii=False)
    case.status = "sent_back"
    session.add(case)
    _audit(session, officer, case_code, "missing_list_sent")
    session.commit()
    return missing_list


@router.post("/{case_code}/validate")
def officer_validate_case(
    case_code: str,
    officer: OfficerRecord = Depends(get_current_officer),
    session: Session = Depends(get_session),
):
    case = _find_case(case_code, session)
    if case is None:
        return _error(404, "not_found", "Dossier introuvable.", "الملف غير موجود.")
    verdict = json.loads(case.verdict_json) if case.verdict_json else None
    if case.status != "complete" or not verdict or not verdict.get("can_issue_qr"):
        return _error(
            409,
            "case_not_complete",
            "Le dossier n’est pas complet et ne peut pas être validé.",
            "الملف غير مكتمل ولا يمكن اعتماده.",
        )
    case.status = "validated"
    session.add(case)
    _audit(session, officer, case_code, "case_validated")
    session.commit()
    session.refresh(case)
    return _case_payload(case, session)
