import hashlib
import hmac
import json
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Depends, File, Header, Request, UploadFile
from fastapi.responses import JSONResponse, Response
from pydantic import ValidationError
from sqlmodel import Session, select

from app.config import (
    CASE_TTL_HOURS,
    DEMO_MODE,
    MAX_DOCUMENTS_PER_CASE,
    MAX_FILE_BYTES,
    MAX_FILES_PER_DOCUMENT,
    PROCEDURES_DIR,
)
from app.database import get_session
from app.models.records import CaseRecord, DocumentFileRecord, DocumentRecord
from app.rules.completeness import compute_verdict
from app.rules.dates import parse_date, parse_issue_date
from app.rules.privacy import mask_sensitive_fields
from app.schemas.cases import CreateCaseRequest
from app.schemas.extraction import ExtractionSchema
from app.storage import (
    InvalidUpload,
    delete_case_storage,
    delete_document_storage,
    detect_and_validate,
    save_upload,
)

router = APIRouter(prefix="/cases", tags=["cases"])


def _error(
    status: int,
    code: str,
    fr: str,
    ar: str,
    darija: str | None = None,
    retryable: bool = False,
):
    return JSONResponse(
        status_code=status,
        content={
            "error": {
                "code": code,
                "message": {"fr": fr, "ar": ar, "darija": darija},
                "retryable": retryable,
                "details": None,
            }
        },
    )


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _new_case_code(session: Session) -> str:
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    while True:
        code = "SAH-" + "".join(secrets.choice(alphabet) for _ in range(6))
        if session.get(CaseRecord, code) is None:
            return code


def _load_procedure(procedure_id: str) -> dict | None:
    path = PROCEDURES_DIR / f"{procedure_id}.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if data.get("id") == procedure_id else None


def _document_payload(document: DocumentRecord, session: Session) -> dict:
    files = session.exec(select(DocumentFileRecord).where(DocumentFileRecord.document_id == document.id)).all()
    return {
        "id": document.id,
        "status": document.status,
        "files": [
            {
                "id": item.id,
                "filename": item.filename,
                "content_type": item.content_type,
                "size_bytes": item.size_bytes,
                "pages": item.pages,
            }
            for item in files
        ],
        "demo_document_id": document.demo_document_id,
        "extraction": json.loads(document.extraction_json) if document.extraction_json else None,
        "error": json.loads(document.error_json) if document.error_json else None,
    }


def _case_payload(case: CaseRecord, session: Session) -> dict:
    documents = session.exec(select(DocumentRecord).where(DocumentRecord.case_code == case.case_code)).all()
    return {
        "case_code": case.case_code,
        "procedure_id": case.procedure_id,
        "status": case.status,
        "citizen_name_latin": case.citizen_name_latin,
        "citizen_name_arabic": case.citizen_name_arabic,
        "language": case.language,
        "documents": [_document_payload(doc, session) for doc in documents],
        "verdict": json.loads(case.verdict_json) if case.verdict_json else None,
        "missing_list": json.loads(case.missing_list_json) if case.missing_list_json else None,
        "has_signature": case.has_signature,
        "created_at": case.created_at,
        "expires_at": case.expires_at,
        "demo": case.demo,
    }


def _purge_expired_cases(session: Session) -> None:
    now = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    expired = session.exec(select(CaseRecord).where(CaseRecord.expires_at <= now)).all()
    for case in expired:
        docs = session.exec(select(DocumentRecord).where(DocumentRecord.case_code == case.case_code)).all()
        for doc in docs:
            stored_files = session.exec(
                select(DocumentFileRecord).where(DocumentFileRecord.document_id == doc.id)
            ).all()
            for stored_file in stored_files:
                session.delete(stored_file)
            session.delete(doc)
        session.delete(case)
        delete_case_storage(case.case_code)
    if expired:
        session.commit()


def _authorized_case(case_code: str, token: str | None, session: Session):
    _purge_expired_cases(session)
    case = session.get(CaseRecord, case_code)
    if case is None:
        return None, _error(
            404,
            "not_found",
            "Dossier introuvable.",
            "الملف غير موجود.",
            "الملف ما لقيناهش.",
        )
    if not token or not hmac.compare_digest(case.token_hash, _hash_token(token)):
        return None, _error(
            401,
            "unauthorized",
            "Jeton de dossier invalide.",
            "رمز الملف غير صالح.",
            "رمز الملف ماشي صحيح.",
        )
    return case, None


def _recompute(case: CaseRecord, session: Session, procedure: dict) -> None:
    docs = session.exec(select(DocumentRecord).where(DocumentRecord.case_code == case.case_code)).all()
    document_data = [
        {
            "id": doc.id,
            "status": doc.status,
            "extraction": json.loads(doc.extraction_json) if doc.extraction_json else None,
        }
        for doc in docs
    ]
    verdict = compute_verdict(
        procedure.get("requirements", []),
        document_data,
        citizen_name_latin=case.citizen_name_latin,
        citizen_name_arabic=case.citizen_name_arabic,
    )
    case.verdict_json = json.dumps(verdict, ensure_ascii=False)
    case.status = "complete" if verdict["complete"] else "draft"
    session.add(case)


@router.post("", status_code=201)
def create_case(payload: CreateCaseRequest, session: Session = Depends(get_session)):
    _purge_expired_cases(session)
    if _load_procedure(payload.procedure_id) is None:
        return _error(
            404,
            "not_found",
            "Procédure introuvable.",
            "الإجراء غير موجود.",
            "الإجراء ما لقيناهش.",
        )
    token = secrets.token_urlsafe(32)
    now = datetime.now(UTC)
    case = CaseRecord(
        case_code=_new_case_code(session),
        procedure_id=payload.procedure_id,
        status="draft",
        citizen_name_latin=payload.citizen_name_latin,
        citizen_name_arabic=payload.citizen_name_arabic,
        language=payload.language,
        token_hash=_hash_token(token),
        created_at=now.isoformat().replace("+00:00", "Z"),
        expires_at=(now + timedelta(hours=CASE_TTL_HOURS)).isoformat().replace("+00:00", "Z"),
        demo=DEMO_MODE,
    )
    session.add(case)
    session.commit()
    session.refresh(case)
    result = _case_payload(case, session)
    result["case_token"] = token
    return JSONResponse(status_code=201, content=result)


@router.get("/{case_code}")
def get_case(
    case_code: str,
    x_case_token: str | None = Header(default=None),
    session: Session = Depends(get_session),
):
    case, error = _authorized_case(case_code, x_case_token, session)
    return error or _case_payload(case, session)


@router.delete("/{case_code}", status_code=204)
def delete_case(
    case_code: str,
    x_case_token: str | None = Header(default=None),
    session: Session = Depends(get_session),
):
    case, error = _authorized_case(case_code, x_case_token, session)
    if error:
        return error
    documents = session.exec(select(DocumentRecord).where(DocumentRecord.case_code == case_code)).all()
    for document in documents:
        files = session.exec(select(DocumentFileRecord).where(DocumentFileRecord.document_id == document.id)).all()
        for item in files:
            session.delete(item)
        session.delete(document)
    session.delete(case)
    session.commit()
    delete_case_storage(case_code)
    return Response(status_code=204)


@router.post("/{case_code}/documents", status_code=201)
async def upload_document(
    case_code: str,
    files: list[UploadFile] = File(...),
    x_case_token: str | None = Header(default=None),
    session: Session = Depends(get_session),
):
    case, error = _authorized_case(case_code, x_case_token, session)
    if error:
        return error
    if not 1 <= len(files) <= MAX_FILES_PER_DOCUMENT:
        return _error(
            413,
            "too_many_files",
            "Un document doit contenir de 1 à 10 fichiers.",
            "يجب أن تحتوي الوثيقة على ملف واحد إلى 10 ملفات.",
        )
    existing = session.exec(select(DocumentRecord).where(DocumentRecord.case_code == case_code)).all()
    if len(existing) >= MAX_DOCUMENTS_PER_CASE:
        return _error(
            413,
            "too_many_files",
            "Maximum 15 documents par dossier.",
            "الحد الأقصى هو 15 وثيقة في الملف.",
        )

    document_id = uuid.uuid4().hex
    stored_paths: list[str] = []
    records: list[DocumentFileRecord] = []
    try:
        for upload in files:
            data = await upload.read(MAX_FILE_BYTES + 1)
            content_type, pages = detect_and_validate(data)
            path = save_upload(case_code, document_id, upload.filename or "upload", data)
            stored_paths.append(path)
            records.append(
                DocumentFileRecord(
                    id=uuid.uuid4().hex,
                    document_id=document_id,
                    filename=Path(upload.filename or "upload").name,
                    content_type=content_type,
                    size_bytes=len(data),
                    pages=pages,
                    storage_path=path,
                )
            )
    except InvalidUpload as exc:
        delete_document_storage(stored_paths)
        status = 413 if exc.code == "file_too_large" else 415
        return _error(status, exc.code, str(exc), "تعذر قبول الملف المرفوع.")

    document = DocumentRecord(id=document_id, case_code=case_code, status="uploaded")
    session.add(document)
    for record in records:
        session.add(record)
    case.status = "draft"
    case.verdict_json = None
    session.add(case)
    session.commit()
    session.refresh(document)
    return _document_payload(document, session)


@router.delete("/{case_code}/documents/{document_id}", status_code=204)
def delete_document(
    case_code: str,
    document_id: str,
    x_case_token: str | None = Header(default=None),
    session: Session = Depends(get_session),
):
    case, error = _authorized_case(case_code, x_case_token, session)
    if error:
        return error
    document = session.get(DocumentRecord, document_id)
    if document is None or document.case_code != case_code:
        return _error(404, "not_found", "Document introuvable.", "الوثيقة غير موجودة.")
    file_records = session.exec(select(DocumentFileRecord).where(DocumentFileRecord.document_id == document_id)).all()
    paths = [item.storage_path for item in file_records]
    for item in file_records:
        session.delete(item)
    session.delete(document)
    case.status = "draft"
    procedure = _load_procedure(case.procedure_id)
    if procedure:
        _recompute(case, session, procedure)
    session.add(case)
    session.commit()
    delete_document_storage(paths)
    return Response(status_code=204)


@router.post("/{case_code}/documents/{document_id}/analyze")
async def analyze_document(
    case_code: str,
    document_id: str,
    request: Request,
    x_case_token: str | None = Header(default=None),
    session: Session = Depends(get_session),
):
    case, error = _authorized_case(case_code, x_case_token, session)
    if error:
        return error
    document = session.get(DocumentRecord, document_id)
    if document is None or document.case_code != case_code:
        return _error(404, "not_found", "Document introuvable.", "الوثيقة غير موجودة.")
    if document.status == "done" and document.extraction_json:
        return _document_payload(document, session)
    if DEMO_MODE and not document.demo_document_id:
        return _error(
            409,
            "demo_mode_live_unavailable",
            "L’analyse en direct est indisponible en mode démo.",
            "التحليل المباشر غير متاح في وضع العرض.",
            "التحليل المباشر ما يخدمش في وضع العرض.",
        )

    procedure = _load_procedure(case.procedure_id)
    if procedure is None:
        return _error(404, "not_found", "Procédure introuvable.", "الإجراء غير موجود.")
    provider = getattr(request.app.state, "extraction_provider", None)
    if provider is None:
        return _error(
            502,
            "ai_unavailable",
            "Le service d’analyse n’est pas encore disponible.",
            "خدمة تحليل الوثائق غير متاحة حالياً.",
            retryable=True,
        )

    file_records = session.exec(select(DocumentFileRecord).where(DocumentFileRecord.document_id == document_id)).all()
    paths = [Path(item.storage_path) for item in file_records]
    if not paths or any(not path.is_file() for path in paths):
        return _error(
            404,
            "not_found",
            "Fichier du document introuvable.",
            "ملف الوثيقة غير موجود.",
        )

    document.status = "analyzing"
    document.error_json = None
    session.add(document)
    session.commit()
    try:
        raw_extraction = await provider.extract_document(files=paths, procedure=procedure)
        extraction = ExtractionSchema.model_validate(raw_extraction).model_dump(mode="json")
        extraction["fields"] = mask_sensitive_fields(extraction["fields"])
        issue_date = parse_issue_date(extraction.get("issue_date_raw"))
        expiry_date = parse_date(extraction.get("expiry_date_raw"))
        extraction["issue_date_iso"] = issue_date.isoformat() if issue_date else None
        extraction["expiry_date_iso"] = expiry_date.isoformat() if expiry_date else None
    except TimeoutError:
        document.status = "failed"
        document.error_json = json.dumps(
            {
                "code": "ai_timeout",
                "message": {
                    "fr": "Le service d’analyse a dépassé le délai autorisé.",
                    "ar": "تجاوزت خدمة التحليل المهلة المحددة.",
                },
                "retryable": True,
                "details": None,
            },
            ensure_ascii=False,
        )
        session.add(document)
        session.commit()
        return JSONResponse(status_code=504, content={"error": json.loads(document.error_json)})
    except ValidationError:
        document.status = "failed"
        document.error_json = json.dumps(
            {
                "code": "ai_invalid_response",
                "message": {
                    "fr": "La réponse du service d’analyse est invalide.",
                    "ar": "استجابة خدمة التحليل غير صالحة.",
                },
                "retryable": True,
                "details": None,
            },
            ensure_ascii=False,
        )
        session.add(document)
        session.commit()
        return JSONResponse(status_code=502, content={"error": json.loads(document.error_json)})
    except Exception:
        document.status = "failed"
        document.error_json = json.dumps(
            {
                "code": "ai_unavailable",
                "message": {
                    "fr": "Le service d’analyse est temporairement indisponible.",
                    "ar": "خدمة التحليل غير متاحة مؤقتاً.",
                },
                "retryable": True,
                "details": None,
            },
            ensure_ascii=False,
        )
        session.add(document)
        session.commit()
        return JSONResponse(status_code=502, content={"error": json.loads(document.error_json)})

    document.status = "done"
    document.extraction_json = json.dumps(extraction, ensure_ascii=False)
    document.error_json = None
    session.add(document)
    _recompute(case, session, procedure)
    session.commit()
    session.refresh(document)
    return _document_payload(document, session)


@router.post("/{case_code}/qr")
def issue_qr(
    case_code: str,
    x_case_token: str | None = Header(default=None),
    session: Session = Depends(get_session),
):
    case, error = _authorized_case(case_code, x_case_token, session)
    if error:
        return error
    verdict = json.loads(case.verdict_json) if case.verdict_json else None
    if not verdict or not verdict.get("can_issue_qr"):
        return _error(
            409,
            "case_not_complete",
            "Le dossier n’est pas encore complet.",
            "الملف لم يكتمل بعد.",
            "الملف مازال ما كملش.",
        )
    return {
        "case_code": case.case_code,
        "payload": f"SAHLA:{case.case_code}",
        "issued_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
    }
