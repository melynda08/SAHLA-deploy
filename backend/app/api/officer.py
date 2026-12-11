"""Officer review, missing-list and validation actions."""

import json
import logging
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from fastapi.concurrency import run_in_threadpool
from sqlmodel import Session

from app import ai_runtime
from app.ai.catalog import all_labels
from app.ai.errors import AiModuleError
from app.ai.translate import translate_note
from app.api.auth import get_current_officer
from app.api.cases import _case_payload, _error, _load_procedure, _purge_expired_cases
from app.database import get_session
from app.models.records import AuditLogRecord, CaseRecord, OfficerRecord
from app.schemas.cases import MissingListRequest

logger = logging.getLogger("sahla.api.officer")
router = APIRouter(prefix="/officer/cases", tags=["officer"])


async def translate_officer_note(note_fr: str, glossary: list[dict]) -> dict:
    """Henna's translate_note (app/ai/translate.py): fr -> ar + darija. Numbers and document names
    are checked in code; if a translation changes one, or the AI is unavailable (demo mode), that
    language gets the French text: never an invented or empty translation."""
    try:
        return await run_in_threadpool(
            translate_note, note_fr, ai_runtime.gemini_client(), glossary=glossary
        )
    except AiModuleError:
        logger.warning("Officer note translation unavailable; keeping French")
        return {"fr": note_fr, "ar": note_fr, "darija": note_fr}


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
    glossary = all_labels([procedure])  # document names must survive the translation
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
            label = await translate_officer_note(item.free_text_fr.strip(), glossary)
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
        note = await translate_officer_note(payload.note_fr.strip(), glossary)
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
