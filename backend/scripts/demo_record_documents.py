"""Record REAL Gemini extractions of the demo documents (Person 3).

Run from backend/ with a real GEMINI_API_KEY and GEMINI_MODEL in .env:

    python -m scripts.demo_record_documents --procedure <procedure_id>
    python -m scripts.demo_record_documents --procedure <procedure_id> --only <demo_document_id>

Input : data/demo/documents/<id>/        (pages of one document, read in file-name order)
        data/procedures/<procedure_id>.json
Output: data/demo/responses/<id>.json    (extraction + model name + date + file hashes)

DemoExtractionProvider replays these files offline. This script never writes a result that did not
come from a real Gemini call. Can be called from scripts/demo_record.py (shared with Person 2).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.ai import extraction_gemini  # noqa: E402
from app.ai.extract_document import (  # noqa: E402
    PROMPT_VERSION,
    RECORDING_KIND,
    ExtractionProvider,
    file_hashes,
)

DOCUMENTS_DIR = BACKEND_DIR / "data" / "demo" / "documents"
RESPONSES_DIR = BACKEND_DIR / "data" / "demo" / "responses"
PROCEDURES_DIR = BACKEND_DIR / "data" / "procedures"
ACCEPTED_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".pdf"}


def document_pages(document_dir: Path) -> list[Path]:
    return sorted(
        path for path in document_dir.iterdir() if path.is_file() and path.suffix.lower() in ACCEPTED_SUFFIXES
    )


async def record(procedure_id: str, only: str | None, documents_dir: Path, responses_dir: Path,
                 procedures_dir: Path, provider: ExtractionProvider | None = None) -> int:
    procedure_path = procedures_dir / f"{procedure_id}.json"
    procedure = json.loads(procedure_path.read_text(encoding="utf-8"))
    provider = provider or ExtractionProvider()
    responses_dir.mkdir(parents=True, exist_ok=True)

    document_dirs = sorted(path for path in documents_dir.iterdir() if path.is_dir()) if documents_dir.is_dir() else []
    if only:
        document_dirs = [path for path in document_dirs if path.name == only]
    if not document_dirs:
        print(f"No demo documents found in {documents_dir}", file=sys.stderr)
        return 1

    failures = 0
    for document_dir in document_dirs:
        pages = document_pages(document_dir)
        if not pages:
            print(f"- {document_dir.name}: no JPEG/PNG/WEBP/PDF file, skipped")
            continue
        try:
            extraction = await provider.extract_document(files=pages, procedure=procedure)
        except Exception as exc:  # report and continue with the next document
            failures += 1
            print(f"- {document_dir.name}: FAILED ({type(exc).__name__}: {exc})", file=sys.stderr)
            continue
        recording = {
            "kind": RECORDING_KIND,
            "demo_document_id": document_dir.name,
            "procedure_id": procedure_id,
            "model": extraction_gemini.model_name(),
            "prompt_version": PROMPT_VERSION,
            "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "files": [page.name for page in pages],
            "file_sha256": file_hashes([page.read_bytes() for page in pages]),
            "extraction": extraction,
        }
        output = responses_dir / f"{document_dir.name}.json"
        output.write_text(json.dumps(recording, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(
            f"- {document_dir.name}: {extraction['document_type']}, readable={extraction['readable']}, "
            f"name={extraction['name_on_document_raw']!r}, issue={extraction['issue_date_raw']!r}, "
            f"expiry={extraction['expiry_date_raw']!r}, confidence={extraction['confidence']} -> {output.name}"
        )
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--procedure", required=True, help="procedure id (file data/procedures/<id>.json)")
    parser.add_argument("--only", help="record a single demo document id")
    args = parser.parse_args()

    try:
        import app.config  # noqa: F401  (loads .env)
    except Exception:
        pass
    if not os.getenv("GEMINI_API_KEY") or not os.getenv("GEMINI_MODEL"):
        print("GEMINI_API_KEY and GEMINI_MODEL must be set: recordings must come from a real Gemini call.",
              file=sys.stderr)
        return 2
    return asyncio.run(record(args.procedure, args.only, DOCUMENTS_DIR, RESPONSES_DIR, PROCEDURES_DIR))


if __name__ == "__main__":
    raise SystemExit(main())
