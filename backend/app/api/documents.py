"""Bundled fictional demo-document listing and attachment."""

import json
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, Header
from fastapi.responses import JSONResponse
from sqlmodel import Session, select

from app.api.cases import _authorized_case, _document_payload, _prepare_extraction
from app.config import DEMO_DOCUMENTS_DIR, MAX_DOCUMENTS_PER_CASE
from app.database import get_session
from app.demo.recorded import load_recorded_response
from app.models.records import DocumentFileRecord, DocumentRecord
from app.schemas.cases import DemoDocumentRequest
from app.storage import (
    InvalidUpload,
    delete_document_storage,
    detect_and_validate,
    safe_filename,
    save_upload,
)

router = APIRouter(tags=["documents"])


def _demo_files(document_id: str) -> list[Path]:
    unresolved_folder = DEMO_DOCUMENTS_DIR / document_id
    if unresolved_folder.is_symlink():
        return []
    folder = unresolved_folder.resolve()
    if folder.parent != DEMO_DOCUMENTS_DIR.resolve() or not folder.is_dir():
        return []
    return sorted(
        path for path in folder.iterdir() if path.is_file() and not path.is_symlink()
    )


@router.get("/demo/documents")
def list_demo_documents():
    """List only demo assets that have both source files and a recorded extraction."""
    if not DEMO_DOCUMENTS_DIR.is_dir():
        return []
    items = []
    labels = _demo_labels()
    for folder in sorted(DEMO_DOCUMENTS_DIR.iterdir()):
        if not folder.is_dir() or folder.is_symlink():
            continue
        document_id = folder.name
        recorded = load_recorded_response(document_id)
        if not _demo_files(document_id) or recorded is None:
            continue
        try:
            _prepare_extraction(recorded)
        except (TypeError, ValueError):
            continue
        # Labels come from data/demo/documents/labels.json; the folder ID is the fallback.
        label = labels.get(document_id)
        if not isinstance(label, dict) or not label.get("fr"):
            label = {"fr": document_id, "ar": document_id, "darija": document_id}
        items.append({"id": document_id, "label": label, "thumbnail_url": ""})
    return items


def _demo_labels() -> dict:
    path = DEMO_DOCUMENTS_DIR / "labels.json"
    if path.is_symlink() or not path.is_file():
        return {}
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return {}
    return value if isinstance(value, dict) else {}


@router.post("/cases/{case_code}/documents/demo", status_code=201)
def attach_demo_document(
    case_code: str,
    payload: DemoDocumentRequest,
    x_case_token: str | None = Header(default=None),
    session: Session = Depends(get_session),
):
    case, error = _authorized_case(case_code, x_case_token, session)
    if error:
        return error
    files = _demo_files(payload.demo_document_id)
    recorded = load_recorded_response(payload.demo_document_id)
    if not files or recorded is None:
        return JSONResponse(
            status_code=404,
            content={
                "error": {
                    "code": "not_found",
                    "message": {
                        "fr": "Document démo introuvable.",
                        "ar": "الوثيقة التجريبية غير موجودة.",
                        "darija": "الوثيقة التجريبية ما لقيناهش.",
                    },
                    "retryable": False,
                    "details": None,
                }
            },
        )
    if len(files) > 10:
        return JSONResponse(
            status_code=413,
            content={
                "error": {
                    "code": "too_many_files",
                    "message": {
                        "fr": "Un document doit contenir au maximum 10 fichiers.",
                        "ar": "يجب ألا تحتوي الوثيقة على أكثر من 10 ملفات.",
                        "darija": "ما تزيدش على 10 ملفات في نفس الوثيقة.",
                    },
                    "retryable": False,
                    "details": None,
                }
            },
        )
    try:
        _prepare_extraction(recorded)
    except (TypeError, ValueError):
        return JSONResponse(
            status_code=404,
            content={
                "error": {
                    "code": "not_found",
                    "message": {
                        "fr": "Réponse enregistrée introuvable ou invalide.",
                        "ar": "الاستجابة المسجلة غير موجودة أو غير صالحة.",
                        "darija": "الاستجابة المسجلة ما لقيناهاش ولا ماشي صحيحة.",
                    },
                    "retryable": False,
                    "details": None,
                }
            },
        )
    existing = session.exec(
        select(DocumentRecord).where(DocumentRecord.case_code == case_code)
    ).all()
    if len(existing) >= MAX_DOCUMENTS_PER_CASE:
        return JSONResponse(
            status_code=413,
            content={
                "error": {
                    "code": "too_many_files",
                    "message": {
                        "fr": "Maximum 15 documents par dossier.",
                        "ar": "الحد الأقصى هو 15 وثيقة في الملف.",
                        "darija": "ما تقدرش تزيد أكثر من 15 وثيقة.",
                    },
                    "retryable": False,
                    "details": None,
                }
            },
        )

    document_id = uuid.uuid4().hex
    saved_paths: list[str] = []
    records: list[DocumentFileRecord] = []
    try:
        for position, source in enumerate(files):
            if source.stat().st_size > 10 * 1024 * 1024:
                raise InvalidUpload("file_too_large", "File exceeds 10 MB")
            data = source.read_bytes()
            content_type, pages = detect_and_validate(data)
            filename = safe_filename(source.name)
            stored_path = save_upload(case_code, document_id, data, content_type)
            saved_paths.append(stored_path)
            records.append(
                DocumentFileRecord(
                    id=uuid.uuid4().hex,
                    document_id=document_id,
                    filename=filename,
                    content_type=content_type,
                    size_bytes=len(data),
                    pages=pages,
                    storage_path=stored_path,
                    position=position,
                )
            )
    except (OSError, InvalidUpload) as exc:
        delete_document_storage(saved_paths)
        message = (
            str(exc)
            if isinstance(exc, InvalidUpload)
            else "Unable to read demo document"
        )
        code = exc.code if isinstance(exc, InvalidUpload) else "not_found"
        status = (
            (413 if exc.code == "file_too_large" else 415)
            if isinstance(exc, InvalidUpload)
            else 404
        )
        return JSONResponse(
            status_code=status,
            content={
                "error": {
                    "code": code,
                    "message": {
                        "fr": message,
                        "ar": "تعذر قراءة الوثيقة التجريبية.",
                        "darija": "ما قدرناش نقراو الوثيقة التجريبية.",
                    },
                    "retryable": False,
                    "details": None,
                }
            },
        )

    document = DocumentRecord(
        id=document_id,
        case_code=case_code,
        status="uploaded",
        demo_document_id=payload.demo_document_id,
    )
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
        delete_document_storage(saved_paths)
        raise
    session.refresh(document)
    return _document_payload(document, session)
