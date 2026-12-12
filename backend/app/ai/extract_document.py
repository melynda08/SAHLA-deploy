"""Document extraction (Person 3): document files + procedure -> Extraction.

The backend calls:

    provider = request.app.state.extraction_provider
    raw = await provider.extract_document(files=paths, procedure=procedure)

`raw` is a dict shaped like the contract's `Extraction`, WITHOUT `issue_date_iso` /
`expiry_date_iso`: ISO dates are computed by `app/rules/dates.py`, never by the model.

The AI only reads. It never decides if a document is valid, expired or complete.

Errors raised (the analyze route maps them):
- TimeoutError             -> 504 ai_timeout
- pydantic.ValidationError -> 502 ai_invalid_response (after one retry)
- anything else            -> 502 ai_unavailable (e.g. ExtractionUnavailableError, no API key)
"""

from __future__ import annotations

import asyncio
import copy
import hashlib
import json
import os
import re
import time
from collections.abc import Awaitable, Callable, Sequence
from io import BytesIO
from pathlib import Path
from typing import Literal

from PIL import Image, ImageOps
from pydantic import BaseModel, ConfigDict, ValidationError

from app.ai import extraction_gemini
from app.ai.extraction_gemini import ExtractionUnavailableError, FilePart

try:  # loads .env like the rest of the backend, when available
    import app.config  # noqa: F401
except Exception:  # pragma: no cover
    pass

PROMPT_VERSION = "extract_document_v1"
PROMPT_PATH = Path(__file__).parent / "prompts" / f"{PROMPT_VERSION}.txt"
IMAGE_MAX_SIDE = 2000
JPEG_QUALITY = 90
REDACTED = "[REDACTED]"
OTHER_TYPE = "other"
UNKNOWN_TYPE = "unknown"
OTHER_FIELD_KEY = "other"

GenerateFn = Callable[[str, list[FilePart], dict], Awaitable[str]]

__all__ = [
    "ExtractionProvider",
    "DemoExtractionProvider",
    "DemoRecordingMissingError",
    "ExtractionUnavailableError",
    "PROMPT_VERSION",
    "cache_key_for_files",
    "mask_text",
]


# ---------------------------------------------------------------- model output


class _ModelField(BaseModel):
    model_config = ConfigDict(extra="ignore")
    key: str
    value: str


class _ModelExtraction(BaseModel):
    """What Gemini must return. Validated before anything is used."""

    model_config = ConfigDict(extra="ignore")
    document_type: str
    readable: bool
    unreadable_reason: str | None = None
    name_on_document_raw: str | None = None
    issue_date_raw: str | None = None
    expiry_date_raw: str | None = None
    issuing_authority: str | None = None
    fields: list[_ModelField]
    handwritten: bool
    confidence: Literal["high", "medium", "low"]


def _nullable_string() -> dict:
    return {"type": ["string", "null"]}


def response_schema(document_types: Sequence[str], field_keys: Sequence[str]) -> dict:
    """JSON schema sent to Gemini for structured output (raw values only, no ISO dates)."""
    field_key_schema: dict = {"type": "string"}
    if field_keys:
        field_key_schema = {"type": "string", "enum": list(field_keys)}
    return {
        "type": "object",
        "properties": {
            "document_type": {"type": "string", "enum": list(document_types) + [OTHER_TYPE, UNKNOWN_TYPE]},
            "readable": {"type": "boolean"},
            "unreadable_reason": _nullable_string(),
            "name_on_document_raw": _nullable_string(),
            "issue_date_raw": _nullable_string(),
            "expiry_date_raw": _nullable_string(),
            "issuing_authority": _nullable_string(),
            "fields": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {"key": field_key_schema, "value": {"type": "string"}},
                    "required": ["key", "value"],
                },
            },
            "handwritten": {"type": "boolean"},
            "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
        },
        "required": [
            "document_type",
            "readable",
            "unreadable_reason",
            "name_on_document_raw",
            "issue_date_raw",
            "expiry_date_raw",
            "issuing_authority",
            "fields",
            "handwritten",
            "confidence",
        ],
    }


# ---------------------------------------------------------------- procedure -> prompt


def _requirements(procedure: dict) -> list[dict]:
    """Requirements that a document can satisfy. Eligibility conditions are checked by the officer at
    the counter (app/rules/completeness.py), so the model is never asked to find one in a document."""
    return [
        item
        for item in procedure.get("requirements") or []
        if isinstance(item, dict) and item.get("document_type") != "eligibility_condition"
    ]


def procedure_document_types(procedure: dict) -> list[str]:
    seen: list[str] = []
    for item in _requirements(procedure):
        doc_type = str(item.get("document_type") or "").strip()
        if doc_type and doc_type not in seen:
            seen.append(doc_type)
    return seen


def procedure_field_keys(procedure: dict) -> list[str]:
    seen: list[str] = []
    for item in _requirements(procedure):
        for key in item.get("required_fields") or []:
            key = str(key).strip()
            if key and key not in seen:
                seen.append(key)
    return seen


def _label(item: dict) -> str:
    label = item.get("label")
    if isinstance(label, dict):
        return str(label.get("fr") or label.get("ar") or "").strip()
    return str(label or "").strip()


def build_prompt(procedure: dict, page_count: int) -> str:
    type_lines = []
    for item in _requirements(procedure):
        doc_type = str(item.get("document_type") or "").strip()
        if not doc_type:
            continue
        label = _label(item)
        fields = ", ".join(str(key) for key in item.get("required_fields") or []) or "none"
        type_lines.append(f'- "{doc_type}"' + (f" ({label})" if label else "") + f" - required fields: {fields}")
    field_keys = procedure_field_keys(procedure)
    template = PROMPT_PATH.read_text(encoding="utf-8")
    return template.format(
        page_count=page_count,
        procedure_id=procedure.get("id", "unknown"),
        document_types="\n".join(type_lines) or "- (no document type listed)",
        required_fields="\n".join(f'- "{key}"' for key in field_keys) or "- (none: return an empty list)",
    )


# ---------------------------------------------------------------- files


def _sniff_mime(data: bytes) -> str:
    if data.startswith(b"%PDF"):
        return "application/pdf"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    raise ValueError("Unsupported file type: only JPEG, PNG, WEBP and PDF are accepted")


def prepare_image(data: bytes) -> bytes:
    """Fix rotation, resize to max 2000 px on the longest side, re-encode as JPEG.

    Re-encoding also drops EXIF metadata (GPS, device) before the image leaves the server.
    """
    with Image.open(BytesIO(data)) as opened:
        image = ImageOps.exif_transpose(opened)
        if image.mode in ("RGBA", "LA", "P"):
            image = image.convert("RGBA")
            background = Image.new("RGB", image.size, (255, 255, 255))
            background.paste(image, mask=image.getchannel("A"))
            image = background
        elif image.mode != "RGB":
            image = image.convert("RGB")
        if max(image.size) > IMAGE_MAX_SIDE:
            image.thumbnail((IMAGE_MAX_SIDE, IMAGE_MAX_SIDE), Image.Resampling.LANCZOS)
        output = BytesIO()
        image.save(output, format="JPEG", quality=JPEG_QUALITY)
        return output.getvalue()


def prepare_file(data: bytes) -> FilePart:
    mime = _sniff_mime(data)
    if mime == "application/pdf":
        return FilePart(data=data, mime_type=mime)  # PDFs are sent as they are
    return FilePart(data=prepare_image(data), mime_type="image/jpeg")


def file_hashes(contents: Sequence[bytes]) -> list[str]:
    return [hashlib.sha256(data).hexdigest() for data in contents]


def cache_key_for_files(hashes: Sequence[str], procedure_id: str) -> str:
    """SHA-256 of the ordered file hashes (BACKEND.md §4).

    The procedure id and prompt version are included because the prompt depends on them:
    the same photo read for another procedure must not reuse a result built for a different list.
    """
    material = "\n".join([PROMPT_VERSION, procedure_id, *hashes])
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- privacy

SENSITIVE_KEY_PARTS = ("nin", "national_id", "id_number", "identity_number", "social_security", "card_number",
                       "account_number", "numero_identification", "num_identification", "nss")
_LONG_DIGITS = re.compile(r"(?<!\d)\d{8,}(?!\d)")
_GROUPED_DIGITS = re.compile(r"(?<!\d)\d{3,}(?: \d{3,})+(?!\d)")


def _is_sensitive_key(key: str) -> bool:
    normalized = re.sub(r"[^a-z0-9]+", "_", key.casefold()).strip("_")
    return any(
        normalized == part or normalized.startswith(part + "_") or normalized.endswith("_" + part)
        for part in SENSITIVE_KEY_PARTS
    )


def mask_text(value: str | None) -> str | None:
    """Mask long digit sequences (8+ digits, also '1234 5678 9012'). Works with Arabic-Indic digits.

    Dates such as 15/03/2019 or 15 03 2019 are not touched.
    """
    if value is None:
        return None
    value = _LONG_DIGITS.sub(REDACTED, value)

    def grouped(match: re.Match) -> str:
        digits = sum(char.isdigit() for char in match.group(0))
        return REDACTED if digits >= 8 else match.group(0)

    return _GROUPED_DIGITS.sub(grouped, value)


# ---------------------------------------------------------------- normalization


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    return value or None


def to_extraction(model: _ModelExtraction, procedure: dict) -> dict:
    """Model output -> contract Extraction (raw values only), with ID numbers masked."""
    allowed_types = set(procedure_document_types(procedure))
    doc_type = model.document_type.strip()
    if doc_type not in allowed_types and doc_type not in (OTHER_TYPE, UNKNOWN_TYPE):
        doc_type = OTHER_TYPE

    allowed_keys = set(procedure_field_keys(procedure))
    fields = []
    for field in model.fields:
        key = field.key.strip()
        value = field.value.strip()
        if not key or not value:
            continue
        if key not in allowed_keys:
            key = OTHER_FIELD_KEY
        value = REDACTED if _is_sensitive_key(field.key) else mask_text(value)
        fields.append({"key": key, "value": value})

    return {
        "document_type": doc_type,
        "readable": model.readable,
        "unreadable_reason": mask_text(_clean(model.unreadable_reason)),
        "name_on_document_raw": _clean(model.name_on_document_raw),
        "issue_date_raw": _clean(model.issue_date_raw),
        "expiry_date_raw": _clean(model.expiry_date_raw),
        "issuing_authority": mask_text(_clean(model.issuing_authority)),
        "fields": fields,
        "handwritten": model.handwritten,
        "confidence": model.confidence,
    }


# ---------------------------------------------------------------- provider


class ExtractionProvider:
    """Live extraction with Gemini. Plug into the app with:

        app.state.extraction_provider = ExtractionProvider()
    """

    def __init__(self, generate: GenerateFn | None = None, cache_ttl_hours: float | None = None):
        self._generate = generate or extraction_gemini.generate_json
        if cache_ttl_hours is None:
            cache_ttl_hours = float(os.getenv("CASE_TTL_HOURS", "24"))
        self._cache_ttl_s = cache_ttl_hours * 3600
        # In memory only: extracted personal data is never written to disk by this module,
        # and entries expire with the case TTL (24 h by default).
        self._cache: dict[str, tuple[float, dict]] = {}
        self._locks: dict[str, asyncio.Lock] = {}

    # -- cache
    def _cache_get(self, key: str) -> dict | None:
        entry = self._cache.get(key)
        if entry is None:
            return None
        stored_at, value = entry
        if time.monotonic() - stored_at > self._cache_ttl_s:
            self._cache.pop(key, None)
            return None
        return copy.deepcopy(value)

    def _cache_set(self, key: str, value: dict) -> None:
        now = time.monotonic()
        for old_key in [k for k, (t, _) in self._cache.items() if now - t > self._cache_ttl_s]:
            self._cache.pop(old_key, None)
        self._cache[key] = (now, copy.deepcopy(value))

    def clear_cache(self) -> None:
        self._cache.clear()

    # -- main entry point
    async def extract_document(self, files: Sequence[Path | str], procedure: dict) -> dict:
        if not files:
            raise ValueError("A document needs at least one file")
        contents = [Path(path).read_bytes() for path in files]
        key = cache_key_for_files(file_hashes(contents), str(procedure.get("id", "")))

        cached = self._cache_get(key)
        if cached is not None:
            return cached

        lock = self._locks.setdefault(key, asyncio.Lock())
        async with lock:  # the same files analyzed twice at once -> one Gemini call
            cached = self._cache_get(key)
            if cached is not None:
                return cached
            result = await self._extract_uncached(contents, procedure)
            self._cache_set(key, result)
        self._locks.pop(key, None)
        return copy.deepcopy(result)

    async def _extract_uncached(self, contents: list[bytes], procedure: dict) -> dict:
        parts = [prepare_file(data) for data in contents]
        prompt = build_prompt(procedure, page_count=len(parts))
        schema = response_schema(procedure_document_types(procedure), procedure_field_keys(procedure))

        last_error: ValidationError | None = None
        for _ in range(2):  # invalid JSON -> one retry -> ValidationError (ai_invalid_response)
            text = await self._generate(prompt, parts, schema)
            try:
                model = _ModelExtraction.model_validate_json(text or "")
            except ValidationError as exc:
                last_error = exc
                continue
            return to_extraction(model, procedure)
        assert last_error is not None
        raise last_error


# ---------------------------------------------------------------- demo recordings


class DemoRecordingMissingError(RuntimeError):
    """No recorded extraction exists for these files."""


def _backend_dir() -> Path:
    return Path(__file__).resolve().parents[2]


DEFAULT_DEMO_RESPONSES_DIR = _backend_dir() / "data" / "demo" / "responses"
RECORDING_KIND = "document_extraction"


class DemoExtractionProvider:
    """Returns REAL Gemini extractions recorded beforehand by scripts/demo_record_documents.py.

    It never calls Gemini, so it works without internet. It only knows the demo documents:
    any other file raises DemoRecordingMissingError (never a made-up result).
    Recordings are matched by the SHA-256 of the files, so the demo files must not be modified.
    """

    def __init__(self, responses_dir: Path | None = None):
        self.responses_dir = Path(responses_dir or DEFAULT_DEMO_RESPONSES_DIR)

    def _recordings(self) -> list[dict]:
        recordings = []
        if not self.responses_dir.is_dir():
            return recordings
        for path in sorted(self.responses_dir.glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if isinstance(data, dict) and data.get("kind") == RECORDING_KIND:
                recordings.append(data)
        return recordings

    def find(self, hashes: Sequence[str], procedure_id: str | None = None) -> dict | None:
        wanted = sorted(hashes)
        for recording in self._recordings():
            if sorted(recording.get("file_sha256") or []) != wanted:
                continue
            if procedure_id and recording.get("procedure_id") not in (None, procedure_id):
                continue
            return recording
        return None

    async def extract_document(self, files: Sequence[Path | str], procedure: dict) -> dict:
        contents = [Path(path).read_bytes() for path in files]
        recording = self.find(file_hashes(contents), str(procedure.get("id", "")) or None)
        if recording is None:
            raise DemoRecordingMissingError("No recorded extraction for these files")
        return copy.deepcopy(recording["extraction"])
