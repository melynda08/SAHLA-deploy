"""Gemini document extraction. Raw dates are returned; backend rules compute ISO dates."""

import io
import json
from pathlib import Path

from google.genai import types
from PIL import Image

from app.ai.gemini_client import GeminiInvalidResponse, generate_json
from app.config import BACKEND_DIR
from app.schemas.extraction import ExtractionSchema

PROMPT_PATH = BACKEND_DIR / "app" / "ai" / "prompts" / "extract_document_v1.txt"
MAX_IMAGE_DIMENSION = 2000


def _image_part(path: Path) -> types.Part:
    with Image.open(path) as image:
        image_format = (image.format or "PNG").upper()
        image.thumbnail((MAX_IMAGE_DIMENSION, MAX_IMAGE_DIMENSION))
        output = io.BytesIO()
        if image_format not in {"JPEG", "PNG", "WEBP"}:
            image_format = "PNG"
        image.save(output, format=image_format, optimize=True)
    mime_type = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}[
        image_format
    ]
    return types.Part.from_bytes(data=output.getvalue(), mime_type=mime_type)


def _file_part(path: Path) -> types.Part:
    if path.suffix.lower() == ".pdf":
        return types.Part.from_bytes(
            data=path.read_bytes(), mime_type="application/pdf"
        )
    return _image_part(path)


async def extract_document(*, files: list[Path], procedure: dict) -> dict:
    """Extract one logical document from all of its uploaded pages/files."""
    document_types = sorted(
        {
            item.get("document_type", "")
            for item in procedure.get("requirements", [])
            if item.get("document_type")
        }
    )
    required_fields = sorted(
        {
            field
            for item in procedure.get("requirements", [])
            for field in item.get("required_fields", [])
        }
    )
    catalog = {"document_types": document_types, "required_fields": required_fields}
    prompt = PROMPT_PATH.read_text(encoding="utf-8").replace(
        "{procedure_catalog}", json.dumps(catalog, ensure_ascii=False, indent=2)
    )
    parts = [_file_part(path) for path in files]
    result = await generate_json(
        prompt=prompt,
        parts=parts,
        response_model=ExtractionSchema,
        timeout_seconds=40,
    )
    allowed_types = set(document_types) | {"other", "unknown"}
    if result.document_type not in allowed_types:
        raise GeminiInvalidResponse(
            "Gemini returned a document type outside the procedure catalog"
        )
    return result.model_dump(mode="json")
