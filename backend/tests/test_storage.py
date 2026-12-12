import io
import stat

import pytest
from pypdf import PdfWriter

from app import storage


def make_pdf(page_count=1, password=None):
    writer = PdfWriter()
    for _ in range(page_count):
        writer.add_blank_page(width=100, height=100)
    if password:
        writer.encrypt(password)
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


def test_pdf_page_limit_and_encryption():
    assert storage.detect_and_validate(make_pdf(20)) == ("application/pdf", 20)
    with pytest.raises(storage.InvalidUpload) as too_many:
        storage.detect_and_validate(make_pdf(21))
    assert too_many.value.code == "corrupted_file"
    with pytest.raises(storage.InvalidUpload) as encrypted:
        storage.detect_and_validate(make_pdf(password="secret"))
    assert encrypted.value.code == "corrupted_file"


def test_empty_and_corrupted_files_are_rejected():
    with pytest.raises(storage.InvalidUpload) as empty:
        storage.detect_and_validate(b"")
    assert empty.value.code == "corrupted_file"
    with pytest.raises(storage.InvalidUpload) as corrupted_pdf:
        storage.detect_and_validate(b"%PDF-not-a-real-pdf")
    assert corrupted_pdf.value.code == "corrupted_file"


def test_storage_uses_private_permissions_and_deletes_document_directory(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(storage, "STORAGE_DIR", tmp_path / "private")
    path = storage.save_upload(
        "SAH-ABC234", "document-id", b"private-data", "image/png"
    )
    file_path = storage.Path(path)
    assert stat.S_IMODE(file_path.stat().st_mode) == 0o600
    assert stat.S_IMODE(file_path.parent.stat().st_mode) == 0o700
    assert stat.S_IMODE((tmp_path / "private").stat().st_mode) == 0o700
    storage.delete_document_storage([path])
    assert not file_path.exists()
    assert not file_path.parent.exists()


def test_filename_sanitization_removes_paths_and_control_characters():
    assert storage.safe_filename("../../private/passport.png") == "passport.png"
    assert storage.safe_filename(r"C:\\temp\\scan.png") == "scan.png"
    assert storage.safe_filename("\x00\n") == "upload"


def test_storage_extension_comes_from_validated_content_type(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "STORAGE_DIR", tmp_path / "private")
    path = storage.save_upload("SAH-ABC234", "document-id", b"png-data", "image/png")
    assert storage.Path(path).suffix == ".png"
