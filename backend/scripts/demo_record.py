"""Record REAL Gemini answers for the demo. Run once before the pitch, with a real key in .env:

    cd backend
    python -m scripts.demo_record --procedure-id auto-entrepreneur-registration

1. Demo documents  data/demo/documents/<id>/        -> Imene's scripts/demo_record_documents.py
                                                       -> data/demo/responses/<id>.json
2. Demo voice questions  data/demo/questions/<id>.<ext> -> Henna's ask_audio + TTS
                                                       -> data/demo/responses/<id>.json
                                                          data/demo/audio/<id>.wav
   (replayed offline by GET /demo/questions and POST /assistant/ask-demo)

Demo TEXT questions are recorded by Henna's scripts/ai_record_demo.py.
This script never writes a result that did not come from a real Gemini call.
"""

import argparse
import asyncio
import json
import re
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import ai_runtime  # loads .env
from app.ai.assistant import ask_audio
from app.ai.tts import audio_path, synthesize
from app.config import (
    DEMO_DOCUMENTS_DIR,
    DEMO_RESPONSES_DIR,
    PROCEDURES_DIR,
    STORAGE_DIR,
)
from scripts import demo_record_documents

QUESTIONS_DIR = BACKEND_DIR / "data" / "demo" / "questions"
DEMO_AUDIO_DIR = BACKEND_DIR / "data" / "demo" / "audio"
SAFE_ID = re.compile(r"[a-zA-Z0-9_-]{1,100}")
AUDIO_MIME_TYPES = {
    ".webm": "audio/webm",
    ".ogg": "audio/ogg",
    ".mp4": "audio/mp4",
    ".mpeg": "audio/mpeg",
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
}


def record_questions(procedure_id: str) -> int:
    """Real ask_audio call on each recorded voice question. Returns the number of failures."""
    client = ai_runtime.gemini_client()
    catalog = ai_runtime.catalog()
    files = sorted(QUESTIONS_DIR.iterdir()) if QUESTIONS_DIR.is_dir() else []
    failures = 0
    for question_file in files:
        mime_type = AUDIO_MIME_TYPES.get(question_file.suffix.lower())
        if (
            mime_type is None
            or question_file.is_symlink()
            or not question_file.is_file()
            or not SAFE_ID.fullmatch(question_file.stem)
        ):
            continue
        try:
            answer = ask_audio(
                question_file.read_bytes(),
                mime_type,
                catalog,
                client,
                procedure_id=procedure_id,
            ).model_dump()
        except Exception as exc:  # noqa: BLE001  (report and go on with the next question)
            failures += 1
            print(f"- {question_file.name}: FAILED ({type(exc).__name__}: {exc})", file=sys.stderr)
            continue

        audio_url = synthesize(answer["answer"], answer["answer_language"], client, STORAGE_DIR)
        generated = audio_path(audio_url.rsplit("/", 1)[-1], STORAGE_DIR) if audio_url else None
        if generated is not None:
            DEMO_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copy2(generated, DEMO_AUDIO_DIR / f"{question_file.stem}.wav")

        DEMO_RESPONSES_DIR.mkdir(parents=True, exist_ok=True)
        recording = {
            **answer,
            "audio_url": None,  # the route points to data/demo/audio/<id>.wav when it exists
            "demo": True,
            "model": client.model,
            "recorded_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        }
        (DEMO_RESPONSES_DIR / f"{question_file.stem}.json").write_text(
            json.dumps(recording, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"- {question_file.name}: {answer['transcript']!r} -> recorded")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--procedure-id", required=True, help="procedure that grounds the answers and extractions"
    )
    args = parser.parse_args()
    if ai_runtime.gemini_client() is None:
        print(
            "A real GEMINI_API_KEY (or GOOGLE_API_KEY) is needed and DEMO_MODE must be false: "
            "recordings must come from a real Gemini call.",
            file=sys.stderr,
        )
        return 2

    print("Demo documents:")
    documents_status = asyncio.run(
        demo_record_documents.record(
            args.procedure_id, None, DEMO_DOCUMENTS_DIR, DEMO_RESPONSES_DIR, PROCEDURES_DIR
        )
    )
    print("Demo voice questions:")
    question_failures = record_questions(args.procedure_id)
    return 1 if documents_status or question_failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
