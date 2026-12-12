import io
import os
import shutil
import uuid
import warnings
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from pypdf import PdfReader

from app.config import MAX_FILE_BYTES, MAX_PDF_PAGES, STORAGE_DIR


def safe_filename(filename: str) -> str:
    """Keep a display filename without path separators or control characters."""
    basename = filename.replace("\\", "/").split("/")[-1]
    cleaned = "".join(character for character in basename if character.isprintable())
    return cleaned.strip()[:255] or "upload"


class InvalidUpload(ValueError):
    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(message)


def detect_and_validate(data: bytes) -> tuple[str, int | None]:
    if not data:
        raise InvalidUpload("corrupted_file", "Empty file")
    if len(data) > MAX_FILE_BYTES:
        raise InvalidUpload("file_too_large", "File exceeds 10 MB")

    if data.startswith(b"%PDF-"):
        try:
            reader = PdfReader(io.BytesIO(data), strict=True)
            if reader.is_encrypted:
                raise InvalidUpload("corrupted_file", "Encrypted PDF is not supported")
            pages = len(reader.pages)
            if pages < 1 or pages > MAX_PDF_PAGES:
                raise InvalidUpload("corrupted_file", "PDF must contain 1 to 20 pages")
            return "application/pdf", pages
        except InvalidUpload:
            raise
        except Exception as exc:
            raise InvalidUpload("corrupted_file", "Invalid PDF") from exc

    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        expected = "image/png"
    elif data.startswith(b"\xff\xd8\xff"):
        expected = "image/jpeg"
    elif len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        expected = "image/webp"
    else:
        raise InvalidUpload("unsupported_file", "Unsupported file type")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as image:
                image.verify()
    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ) as exc:
        raise InvalidUpload("corrupted_file", "Invalid image") from exc
    return expected, None


def save_upload(
    case_code: str, document_id: str, data: bytes, content_type: str
) -> str:
    # Derive the stored extension from validated file content, never from the client filename.
    suffix = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "application/pdf": ".pdf",
    }.get(content_type, "")
    target_dir = STORAGE_DIR / case_code / document_id
    target_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(STORAGE_DIR, 0o700)
    os.chmod(STORAGE_DIR / case_code, 0o700)
    os.chmod(target_dir, 0o700)
    target = target_dir / f"{uuid.uuid4().hex}{suffix}"
    file_descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(file_descriptor, "wb") as output:
            output.write(data)
    except Exception:
        target.unlink(missing_ok=True)
        raise
    return str(target)


def delete_case_storage(case_code: str) -> None:
    shutil.rmtree(STORAGE_DIR / case_code, ignore_errors=True)


def delete_document_storage(paths: list[str]) -> None:
    parents: set[Path] = set()
    for raw_path in paths:
        path = Path(raw_path)
        parents.add(path.parent)
        try:
            path.unlink(missing_ok=True)
        except OSError:
            continue
    for directory in sorted(parents, key=lambda item: len(item.parts), reverse=True):
        try:
            directory.rmdir()
        except OSError:
            pass
