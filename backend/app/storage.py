import io
import uuid
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from pypdf import PdfReader

from app.config import MAX_FILE_BYTES, MAX_PDF_PAGES, STORAGE_DIR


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
        with Image.open(io.BytesIO(data)) as image:
            image.verify()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise InvalidUpload("corrupted_file", "Invalid image") from exc
    return expected, None


def save_upload(case_code: str, document_id: str, filename: str, data: bytes) -> str:
    safe_name = Path(filename).name or "upload"
    target_dir = STORAGE_DIR / case_code / document_id
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{uuid.uuid4().hex}_{safe_name}"
    target.write_bytes(data)
    return str(target)


def delete_case_storage(case_code: str) -> None:
    import shutil

    shutil.rmtree(STORAGE_DIR / case_code, ignore_errors=True)


def delete_document_storage(paths: list[str]) -> None:
    for path in paths:
        try:
            Path(path).unlink(missing_ok=True)
        except OSError:
            pass
