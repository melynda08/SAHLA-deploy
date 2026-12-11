import hashlib
import hmac
import json
import logging
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Depends, File, Header, Request, UploadFile
from fastapi.responses import JSONResponse, Response
from pydantic import ValidationError
from sqlmodel import Session, select

from app import ai_runtime
from app.ai.errors import AiModuleError
from app.api.procedures import load_procedure
from app.config import (
    CASE_TTL_HOURS,
    DEMO_MODE,
    MAX_DOCUMENTS_PER_CASE,
    MAX_FILE_BYTES,
    MAX_FILES_PER_DOCUMENT,
    PROCEDURES_DIR,
)
from app.database import get_session
from app.demo.recorded import load_recorded_response
from app.models.records import (
    CaseRecord,
    DocumentFileRecord,
    DocumentRecord,
    ExtractionCacheRecord,
)
from app.rules.completeness import ELIGIBILITY_CONDITION, compute_verdict
from app.rules.dates import parse_date, parse_issue_date
from app.rules.privacy import mask_sensitive_fields
from app.schemas.cases import CreateCaseRequest
from app.schemas.extraction import ExtractionSchema
from app.storage import (
    InvalidUpload,
    delete_case_storage,
    delete_document_storage,
    detect_and_validate,
    safe_filename,
    save_upload,
)

logger = logging.getLogger("sahla.api.cases")
router = APIRouter(prefix="/cases", tags=["cases"])


async def extract_document(*, files: list[Path], procedure: dict) -> dict:
    """Default document reading: Imene's ExtractionProvider (app/ai/extract_document.py).

    A provider set on app.state.extraction_provider (Imene's wiring and tests) takes precedence.
    """
    return await ai_runtime.extraction_provider().extract_document(
        files=files, procedure=procedure
    )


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
    return load_procedure(procedure_id, directory=PROCEDURES_DIR)


def _document_payload(document: DocumentRecord, session: Session) -> dict:
    files = session.exec(
        select(DocumentFileRecord)
        .where(DocumentFileRecord.document_id == document.id)
        .order_by(DocumentFileRecord.position)
    ).all()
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
        "extraction": json.loads(document.extraction_json)
        if document.extraction_json
        else None,
        "error": json.loads(document.error_json) if document.error_json else None,
    }


def _case_payload(case: CaseRecord, session: Session) -> dict:
    documents = session.exec(
        select(DocumentRecord).where(DocumentRecord.case_code == case.case_code)
    ).all()
    return {
        "case_code": case.case_code,
        "procedure_id": case.procedure_id,
        "status": case.status,
        "citizen_name_latin": case.citizen_name_latin,
        "citizen_name_arabic": case.citizen_name_arabic,
        "language": case.language,
        "documents": [_document_payload(doc, session) for doc in documents],
        "verdict": json.loads(case.verdict_json) if case.verdict_json else None,
        "missing_list": json.loads(case.missing_list_json)
        if case.missing_list_json
        else None,
        "has_signature": case.has_signature,
        "created_at": case.created_at,
        "expires_at": case.expires_at,
        "demo": case.demo,
    }


def _purge_expired_cases(session: Session) -> None:
    now = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    expired = session.exec(select(CaseRecord).where(CaseRecord.expires_at <= now)).all()
    expired_case_codes: list[str] = []
    for case in expired:
        expired_case_codes.append(case.case_code)
        cached = session.exec(
            select(ExtractionCacheRecord).where(
                ExtractionCacheRecord.source_case_code == case.case_code
            )
        ).all()
        for cache_entry in cached:
            session.delete(cache_entry)
        docs = session.exec(
            select(DocumentRecord).where(DocumentRecord.case_code == case.case_code)
        ).all()
        for doc in docs:
            stored_files = session.exec(
                select(DocumentFileRecord).where(
                    DocumentFileRecord.document_id == doc.id
                )
            ).all()
            for stored_file in stored_files:
                session.delete(stored_file)
            session.delete(doc)
        session.delete(case)
    expired_cache = session.exec(
        select(ExtractionCacheRecord).where(ExtractionCacheRecord.expires_at <= now)
    ).all()
    for cache_entry in expired_cache:
        session.delete(cache_entry)
    if expired or expired_cache:
        session.commit()
        for case_code in expired_case_codes:
            delete_case_storage(case_code)


def _authorized_case(
    case_code: str,
    token: str | None,
    session: Session,
    *,
    missing_status: int = 404,
):
    _purge_expired_cases(session)
    case = session.get(CaseRecord, case_code)
    if case is None:
        if missing_status == 401:
            return None, _error(
                401,
                "unauthorized",
                "Jeton de dossier invalide.",
                "رمز الملف غير صالح.",
                "رمز الملف ماشي صحيح.",
            )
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
    docs = session.exec(
        select(DocumentRecord).where(DocumentRecord.case_code == case.case_code)
    ).all()
    document_data = [
        {
            "id": doc.id,
            "status": doc.status,
            "extraction": json.loads(doc.extraction_json)
            if doc.extraction_json
            else None,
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
    procedure = _load_procedure(payload.procedure_id)
    if procedure is None:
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
        expires_at=(now + timedelta(hours=CASE_TTL_HOURS))
        .isoformat()
        .replace("+00:00", "Z"),
        demo=DEMO_MODE,
    )
    session.add(case)
    requirements = procedure.get("requirements") or []
    if requirements and all(
        item.get("document_type") == ELIGIBILITY_CONDITION for item in requirements
    ):
        # Nothing to upload (e.g. ANAE: conditions only, checked at the counter): the verdict is known now.
        _recompute(case, session, procedure)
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
    documents = session.exec(
        select(DocumentRecord).where(DocumentRecord.case_code == case_code)
    ).all()
    for document in documents:
        files = session.exec(
            select(DocumentFileRecord)
            .where(DocumentFileRecord.document_id == document.id)
            .order_by(DocumentFileRecord.position)
        ).all()
        for item in files:
            session.delete(item)
        session.delete(document)
    cached = session.exec(
        select(ExtractionCacheRecord).where(
            ExtractionCacheRecord.source_case_code == case_code
        )
    ).all()
    for cache_entry in cached:
        session.delete(cache_entry)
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
    case, error = _authorized_case(case_code, x_case_token, session, missing_status=401)
    if error:
        return error
    if not 1 <= len(files) <= MAX_FILES_PER_DOCUMENT:
        return _error(
            413,
            "too_many_files",
            "Un document doit contenir de 1 à 10 fichiers.",
            "يجب أن تحتوي الوثيقة على ملف واحد إلى 10 ملفات.",
        )
    existing = session.exec(
        select(DocumentRecord).where(DocumentRecord.case_code == case_code)
    ).all()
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
        for position, upload in enumerate(files):
            data = await upload.read(MAX_FILE_BYTES + 1)
            content_type, pages = detect_and_validate(data)
            filename = safe_filename(upload.filename or "upload")
            path = save_upload(case_code, document_id, data, content_type)
            stored_paths.append(path)
            records.append(
                DocumentFileRecord(
                    id=uuid.uuid4().hex,
                    document_id=document_id,
                    filename=filename,
                    content_type=content_type,
                    size_bytes=len(data),
                    pages=pages,
                    storage_path=path,
                    position=position,
                )
            )
    except InvalidUpload as exc:
        delete_document_storage(stored_paths)
        status = 413 if exc.code == "file_too_large" else 415
        return _error(status, exc.code, str(exc), "تعذر قبول الملف المرفوع.")
    except OSError:
        delete_document_storage(stored_paths)
        logger.exception("Could not store uploaded document for case %s", case_code)
        return _error(
            500,
            "internal_error",
            "Impossible d’enregistrer le fichier.",
            "تعذر حفظ الملف.",
            retryable=True,
        )

    document = DocumentRecord(id=document_id, case_code=case_code, status="uploaded")
    session.add(document)
    for record in records:
        session.add(record)
    case.status = "draft"
    case.verdict_json = None
    session.add(case)
    try:
        session.commit()
    except Exception:
        session.rollback()
        delete_document_storage(stored_paths)
        raise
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
    file_records = session.exec(
        select(DocumentFileRecord)
        .where(DocumentFileRecord.document_id == document_id)
        .order_by(DocumentFileRecord.position)
    ).all()
    paths = [item.storage_path for item in file_records]
    for item in file_records:
        session.delete(item)
    session.delete(document)
    cached = session.exec(
        select(ExtractionCacheRecord).where(
            ExtractionCacheRecord.source_case_code == case_code
        )
    ).all()
    for cache_entry in cached:
        session.delete(cache_entry)
    case.status = "draft"
    procedure = _load_procedure(case.procedure_id)
    if procedure:
        _recompute(case, session, procedure)
    session.add(case)
    session.commit()
    delete_document_storage(paths)
    return Response(status_code=204)


def _prepare_extraction(raw_extraction: dict) -> dict:
    if not isinstance(raw_extraction, dict):
        raise TypeError("Extraction response must be a JSON object")
    if isinstance(raw_extraction.get("extraction"), dict):
        raw_extraction = raw_extraction["extraction"]
    extraction = ExtractionSchema.model_validate(raw_extraction).model_dump(mode="json")
    extraction["fields"] = mask_sensitive_fields(extraction["fields"])
    issue_date = parse_issue_date(extraction.get("issue_date_raw"))
    expiry_date = parse_date(extraction.get("expiry_date_raw"))
    extraction["issue_date_iso"] = issue_date.isoformat() if issue_date else None
    extraction["expiry_date_iso"] = expiry_date.isoformat() if expiry_date else None
    return extraction


def _ordered_content_hash(paths: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in paths:
        file_digest = hashlib.sha256(path.read_bytes()).digest()
        digest.update(file_digest)
    return digest.hexdigest()


def _mark_analysis_failed(
    document: DocumentRecord, session: Session, code: str, fr: str, ar: str, status: int
):
    document.status = "failed"
    document.error_json = json.dumps(
        {
            "code": code,
            "message": {"fr": fr, "ar": ar, "darija": None},
            "retryable": status in {502, 504},
            "details": None,
        },
        ensure_ascii=False,
    )
    session.add(document)
    session.commit()
    return JSONResponse(
        status_code=status, content={"error": json.loads(document.error_json)}
    )


_ANALYSIS_ERRORS = {
    "ai_timeout": (
        "ai_timeout",
        "Le service d’analyse a dépassé le délai autorisé.",
        "تجاوزت خدمة التحليل المهلة المحددة.",
        504,
    ),
    "ai_invalid_response": (
        "ai_invalid_response",
        "La réponse du service d’analyse est invalide.",
        "استجابة خدمة التحليل غير صالحة.",
        502,
    ),
    "ai_unavailable": (
        "ai_unavailable",
        "Le service d’analyse est temporairement indisponible.",
        "خدمة التحليل غير متاحة مؤقتاً.",
        502,
    ),
}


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
    file_records = session.exec(
        select(DocumentFileRecord)
        .where(DocumentFileRecord.document_id == document_id)
        .order_by(DocumentFileRecord.position)
    ).all()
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
        if document.demo_document_id:
            recorded = load_recorded_response(document.demo_document_id)
            if recorded is None:
                raise FileNotFoundError(document.demo_document_id)
            extraction = _prepare_extraction(recorded)
        else:
            content_hash = _ordered_content_hash(paths)
            cached = session.get(ExtractionCacheRecord, content_hash)
            if cached is not None:
                extraction = json.loads(cached.extraction_json)
            else:
                provider = getattr(request.app.state, "extraction_provider", None)
                extract = provider.extract_document if provider else extract_document
                raw_extraction = await extract(files=paths, procedure=procedure)
                extraction = _prepare_extraction(raw_extraction)
                session.add(
                    ExtractionCacheRecord(
                        content_hash=content_hash,
                        extraction_json=json.dumps(extraction, ensure_ascii=False),
                        source_case_code=case.case_code,
                        created_at=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                        expires_at=case.expires_at,
                    )
                )
    except FileNotFoundError:
        return _mark_analysis_failed(
            document,
            session,
            "ai_invalid_response",
            "La réponse enregistrée pour ce document démo est introuvable.",
            "الاستجابة المسجلة لهذه الوثيقة التجريبية غير موجودة.",
            502,
        )
    except json.JSONDecodeError:
        return _mark_analysis_failed(
            document,
            session,
            "ai_invalid_response",
            "La réponse enregistrée pour ce document démo est invalide.",
            "الاستجابة المسجلة لهذه الوثيقة التجريبية غير صالحة.",
            502,
        )
    except TimeoutError:  # Imene's extraction: Gemini took more than 40 s
        return _mark_analysis_failed(document, session, *_ANALYSIS_ERRORS["ai_timeout"])
    except ValidationError:  # invalid JSON from the model, after one retry
        return _mark_analysis_failed(
            document, session, *_ANALYSIS_ERRORS["ai_invalid_response"]
        )
    except AiModuleError as exc:  # Henna's Gemini client errors
        key = exc.code if exc.code in _ANALYSIS_ERRORS else "ai_unavailable"
        return _mark_analysis_failed(document, session, *_ANALYSIS_ERRORS[key])
    except Exception:
        logger.exception("Unexpected document-analysis failure for case %s", case_code)
        return _mark_analysis_failed(
            document,
            session,
            "ai_unavailable",
            "Le service d’analyse est temporairement indisponible.",
            "خدمة التحليل غير متاحة مؤقتاً.",
            502,
        )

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
    case, error = _authorized_case(case_code, x_case_token, session, missing_status=401)
    if error:
        return error
    verdict = json.loads(case.verdict_json) if case.verdict_json else None
    if (
        case.status not in {"complete", "validated"}
        or not verdict
        or not verdict.get("can_issue_qr")
    ):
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
