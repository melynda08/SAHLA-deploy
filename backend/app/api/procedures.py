"""Read-only procedures catalog backed by validated JSON configuration files."""

import json
import re
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.config import PROCEDURES_DIR
from app.schemas.procedures import ProcedureSchema

router = APIRouter(prefix="/procedures", tags=["procedures"])
_PROCEDURE_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def load_procedure(procedure_id: str, *, directory: Path | None = None) -> dict | None:
    if not _PROCEDURE_ID.fullmatch(procedure_id):
        return None
    path = (directory or PROCEDURES_DIR) / f"{procedure_id}.json"
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        procedure = ProcedureSchema.model_validate(raw)
    except (OSError, json.JSONDecodeError, ValidationError):
        return None
    if procedure.id != procedure_id:
        return None
    payload = procedure.model_dump(mode="json")
    for requirement in payload["requirements"]:
        if requirement.get("notes") is None:
            requirement.pop("notes", None)
    return payload


def _not_found():
    return JSONResponse(
        status_code=404,
        content={
            "error": {
                "code": "not_found",
                "message": {
                    "fr": "Procédure introuvable.",
                    "ar": "الإجراء غير موجود.",
                    "darija": "الإجراء ما لقيناهش.",
                },
                "retryable": False,
                "details": None,
            }
        },
    )


@router.get("")
def list_procedures():
    if not PROCEDURES_DIR.is_dir():
        return []
    results = []
    for path in sorted(PROCEDURES_DIR.glob("*.json")):
        procedure = load_procedure(path.stem, directory=PROCEDURES_DIR)
        if procedure is not None:
            results.append(
                {
                    "id": procedure["id"],
                    "agency": procedure["agency"],
                    "title": procedure["title"],
                    "data_status": procedure["data_status"],
                }
            )
    return results


@router.get("/{procedure_id}")
def get_procedure(procedure_id: str):
    procedure = load_procedure(procedure_id)
    return procedure if procedure is not None else _not_found()
