"""Record Gemini extraction and voice-answer responses for the bundled demo assets."""

import argparse
import asyncio
import json
import re
import shutil
from datetime import UTC, datetime

from app.ai.assistant import answer_audio
from app.ai.extract_document import extract_document
from app.ai.tts import audio_path, synthesize
from app.api.cases import _prepare_extraction
from app.api.procedures import load_procedure
from app.config import (
    BACKEND_DIR,
    DEMO_DOCUMENTS_DIR,
    DEMO_RESPONSES_DIR,
    GEMINI_MODEL,
)

QUESTIONS_DIR = BACKEND_DIR / "data" / "demo" / "questions"
DEMO_AUDIO_DIR = BACKEND_DIR / "data" / "demo" / "audio"
AUDIO_MIME_TYPES = {
    ".webm": "audio/webm",
    ".ogg": "audio/ogg",
    ".mp4": "audio/mp4",
    ".mpeg": "audio/mpeg",
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
}


def _write_response(response_id: str, payload: dict) -> None:
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", response_id):
        raise ValueError(f"Unsafe demo asset ID: {response_id}")
    DEMO_RESPONSES_DIR.mkdir(parents=True, exist_ok=True)
    target = DEMO_RESPONSES_DIR / f"{response_id}.json"
    target.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


async def record_demo(procedure_id: str) -> None:
    procedure = load_procedure(procedure_id)
    if procedure is None:
        raise SystemExit(f"Unknown or invalid procedure: {procedure_id}")

    if DEMO_DOCUMENTS_DIR.is_dir():
        for folder in sorted(DEMO_DOCUMENTS_DIR.iterdir()):
            if (
                folder.is_symlink()
                or not folder.is_dir()
                or not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", folder.name)
            ):
                continue
            files = sorted(
                path
                for path in folder.iterdir()
                if path.is_file() and not path.is_symlink()
            )
            if not files:
                continue
            raw = await extract_document(files=files, procedure=procedure)
            extraction = _prepare_extraction(raw)
            _write_response(
                folder.name,
                {
                    "extraction": extraction,
                    "model": GEMINI_MODEL,
                    "recorded_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                },
            )
            print(f"Recorded document extraction: {folder.name}")

    if QUESTIONS_DIR.is_dir():
        DEMO_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
        for question_file in sorted(QUESTIONS_DIR.iterdir()):
            if (
                question_file.is_symlink()
                or not question_file.is_file()
                or not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", question_file.stem)
            ):
                continue
            mime_type = AUDIO_MIME_TYPES.get(question_file.suffix.lower())
            if mime_type is None:
                continue
            answer = await answer_audio(
                audio_bytes=question_file.read_bytes(),
                mime_type=mime_type,
                language="darija",
                procedure_id=procedure_id,
            )
            answer["demo"] = True
            audio_url = await synthesize(answer["answer"], answer["answer_language"])
            if audio_url:
                audio_id = audio_url.rsplit("/", 1)[-1]
                generated_audio = audio_path(audio_id)
                if generated_audio.is_file():
                    shutil.copy2(
                        generated_audio, DEMO_AUDIO_DIR / f"{question_file.stem}.wav"
                    )
                    (DEMO_AUDIO_DIR / f"{question_file.stem}.wav").chmod(0o600)
            answer["audio_url"] = None
            _write_response(
                question_file.stem,
                {
                    **answer,
                    "model": GEMINI_MODEL,
                    "recorded_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                },
            )
            print(f"Recorded demo question: {question_file.stem}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Record demo answers using the configured Gemini models"
    )
    parser.add_argument(
        "--procedure-id",
        required=True,
        help="Procedure whose requirements ground demo extraction and answers",
    )
    args = parser.parse_args()
    asyncio.run(record_demo(args.procedure_id))


if __name__ == "__main__":
    main()
