"""Catalog-grounded text/voice assistant, prerecorded demo questions, and speech endpoints.

The AI work is done by Henna's module (app/ai, see app/ai/README.md); these routes only validate
the HTTP input, apply demo mode and map errors to the contract.
"""

import json
import math
import re
import shutil
import subprocess
from functools import partial
from pathlib import Path

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, JSONResponse
from pydantic import ValidationError

from app import ai_runtime
from app.ai import assistant as ai_assistant
from app.ai import tts as ai_tts
from app.ai.errors import AiModuleError, demo_unavailable
from app.config import BACKEND_DIR, DEMO_DIR, DEMO_MODE, STORAGE_DIR
from app.schemas.assistant import (
    AskDemoRequest,
    AskTextRequest,
    AssistantAnswerSchema,
    TtsRequest,
)

router = APIRouter(tags=["assistant"])
QUESTIONS_DIR = BACKEND_DIR / "data" / "demo" / "questions"
RESPONSES_DIR = BACKEND_DIR / "data" / "demo" / "responses"
RECORDED_AUDIO_DIR = BACKEND_DIR / "data" / "demo" / "audio"
AUDIO_MIME_TYPES = {
    "audio/webm": "audio/webm",
    "audio/ogg": "audio/ogg",
    "audio/mp4": "audio/mp4",
    "audio/mpeg": "audio/mpeg",
    "audio/wav": "audio/wav",
    "audio/x-wav": "audio/wav",
}


def _error(
    status: int,
    code: str,
    fr: str,
    ar: str,
    darija: str | None = None,
    retryable: bool = False,
):
    return JSONResponse(
        status_code=status,
        content={
            "error": {
                "code": code,
                "message": {"fr": fr, "ar": ar, "darija": darija},
                "retryable": retryable,
                "details": None,
            }
        },
    )


def _audio_duration_seconds(data: bytes) -> float | None:
    """Read audio duration via ffprobe; None means the runtime lacks ffprobe or cannot inspect it."""
    executable = shutil.which("ffprobe")
    if executable is None:
        return None
    try:
        result = subprocess.run(
            [
                executable,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                "-i",
                "pipe:0",
            ],
            input=data,
            capture_output=True,
            check=False,
            timeout=5,
        )
        if result.returncode != 0:
            return -1.0
        duration = float(result.stdout.decode("ascii").strip())
        return duration if math.isfinite(duration) and duration >= 0 else -1.0
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return -1.0


def _question_response(question_id: str) -> dict | None:
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", question_id):
        return None
    path = RESPONSES_DIR / f"{question_id}.json"
    if path.is_symlink() or not path.is_file():
        return None
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return None
    if not isinstance(result, dict):
        return None
    if isinstance(result.get("assistant_answer"), dict):
        result = result["assistant_answer"]
    return result if isinstance(result, dict) else None


def _ai_error(exc: AiModuleError):
    """Henna's AiModuleError already carries the contract's code, status and localized message."""
    return JSONResponse(status_code=exc.http_status, content=exc.to_error_body())


def _live_client():
    client = ai_runtime.gemini_client()
    if client is None:  # no API key: never pretend to answer
        raise demo_unavailable("no Gemini client")
    return client


# ---- thin async wrappers around Henna's functions (they block on the network: run in a thread)
async def answer_text(
    *, question: str, language: str | None, procedure_id: str | None
) -> dict:
    answer = await run_in_threadpool(
        ai_assistant.ask_text,
        question,
        ai_runtime.catalog(),
        _live_client(),
        language_hint=language,
        procedure_id=procedure_id,
    )
    return answer.model_dump()


async def answer_audio(
    *,
    audio_bytes: bytes,
    mime_type: str,
    language: str | None,
    procedure_id: str | None,
) -> dict:
    answer = await run_in_threadpool(
        ai_assistant.ask_audio,
        audio_bytes,
        mime_type,
        ai_runtime.catalog(),
        _live_client(),
        language_hint=language,
        procedure_id=procedure_id,
    )
    return answer.model_dump()


async def synthesize(text: str, language: str) -> str | None:
    """Contract audio_url ("/audio/<id>", relative to the API base URL) or None. Never raises.
    Voice order (Henna's tts.py): Azure, then ElevenLabs, then Gemini TTS, each only if its key is set."""
    return await run_in_threadpool(
        partial(
            ai_tts.synthesize,
            azure=ai_runtime.azure_speech(),
            elevenlabs=ai_runtime.elevenlabs_speech(),
        ),
        text,
        language,
        ai_runtime.gemini_client(),
        STORAGE_DIR,
    )


def recorded_audio_path(audio_id: str) -> Path:
    return RECORDED_AUDIO_DIR / f"{audio_id}.wav"


@router.post("/assistant/ask")
async def ask_text(payload: AskTextRequest):
    try:
        if DEMO_MODE:
            # Text questions recorded by Henna's scripts/ai_record_demo.py are replayed
            # (demo: true); any other question -> 409 demo_mode_live_unavailable.
            answer = ai_assistant.recorded_answer(
                payload.question, DEMO_DIR
            ).model_dump()
        else:
            answer = await answer_text(
                question=payload.question,
                language=payload.language_hint,
                procedure_id=payload.procedure_id,
            )
        if payload.want_audio:
            answer["audio_url"] = await synthesize(
                answer["answer"], answer["answer_language"]
            )
        return answer
    except AiModuleError as exc:
        return _ai_error(exc)


@router.post("/assistant/ask-audio")
async def ask_voice(
    audio: UploadFile = File(...),
    language_hint: str | None = Form(default=None),
    procedure_id: str | None = Form(default=None),
):
    if DEMO_MODE:
        return _error(
            409,
            "demo_mode_live_unavailable",
            "Les questions vocales en direct sont indisponibles en mode démo.",
            "الأسئلة الصوتية المباشرة غير متاحة في وضع العرض.",
        )
    if language_hint is not None and language_hint not in {"fr", "ar", "darija"}:
        return _error(400, "validation_error", "Langue invalide.", "اللغة غير صالحة.")
    mime_type = AUDIO_MIME_TYPES.get(
        (audio.content_type or "").split(";")[0].strip().lower()
    )
    if mime_type is None:
        return _error(
            400,
            "validation_error",
            "Format audio non pris en charge.",
            "صيغة الصوت غير مدعومة.",
        )
    data = await audio.read(2 * 1024 * 1024 + 1)
    if not data or len(data) > 2 * 1024 * 1024:
        return _error(
            413,
            "file_too_large",
            "Le fichier audio dépasse 2 Mo ou est vide.",
            "ملف الصوت يتجاوز 2 ميغابايت أو فارغ.",
        )
    # None = ffprobe is not installed: skip the 60 s check (the 2 MB limit still applies)
    # rather than refusing every voice question during the demo.
    duration = _audio_duration_seconds(data)
    if duration is not None and duration < 0:
        return _error(
            400,
            "validation_error",
            "Le fichier audio est invalide.",
            "ملف الصوت غير صالح.",
        )
    if duration is not None and duration > 60:
        return _error(
            413,
            "file_too_large",
            "La durée audio maximale est de 60 secondes.",
            "المدة القصوى للصوت هي 60 ثانية.",
        )
    try:
        answer = await answer_audio(
            audio_bytes=data,
            mime_type=mime_type,
            language=language_hint,
            procedure_id=procedure_id,
        )
        answer["audio_url"] = await synthesize(
            answer["answer"], answer["answer_language"]
        )
        return answer
    except AiModuleError as exc:
        return _ai_error(exc)


@router.get("/demo/questions")
def list_demo_questions():
    if not QUESTIONS_DIR.is_dir() or not RESPONSES_DIR.is_dir():
        return []
    supported = {".webm", ".ogg", ".mp4", ".mpeg", ".mp3", ".wav"}
    result = []
    for path in sorted(QUESTIONS_DIR.iterdir()):
        if (
            path.is_symlink()
            or not path.is_file()
            or path.suffix.lower() not in supported
        ):
            continue
        question_id = path.stem
        recorded = _question_response(question_id)
        if not recorded or not recorded.get("transcript"):
            continue
        language = recorded.get("answer_language", recorded.get("language", "darija"))
        if language not in {"fr", "ar", "darija"}:
            language = "darija"
        result.append(
            {
                "id": question_id,
                "language": language,
                "transcript": recorded["transcript"],
            }
        )
    return result


@router.post("/assistant/ask-demo")
def ask_demo_question(payload: AskDemoRequest):
    recorded = _question_response(payload.demo_question_id)
    if recorded is None:
        return _error(
            404, "not_found", "Question démo introuvable.", "السؤال التجريبي غير موجود."
        )
    try:
        answer = AssistantAnswerSchema.model_validate(recorded).model_dump(mode="json")
    except ValidationError:
        return _error(
            404,
            "not_found",
            "Réponse démo introuvable ou invalide.",
            "إجابة السؤال التجريبي غير موجودة أو غير صالحة.",
        )
    answer["demo"] = True
    answer["transcript"] = recorded.get("transcript")
    if recorded_audio_path(payload.demo_question_id).is_file():
        # Same format as every audio_url: relative to the API base URL (contract).
        answer["audio_url"] = f"/audio/{payload.demo_question_id}"
    else:
        answer["audio_url"] = None
    return answer


@router.post("/tts")
async def text_to_speech(payload: TtsRequest):
    return {"audio_url": await synthesize(payload.text, payload.language)}


@router.get("/audio/{audio_id}")
def get_audio(audio_id: str):
    if not re.fullmatch(r"[a-f0-9]{24}", audio_id) and not re.fullmatch(
        r"[a-zA-Z0-9_-]{1,100}", audio_id
    ):
        return _error(
            404, "not_found", "Fichier audio introuvable.", "ملف الصوت غير موجود."
        )
    path = ai_tts.audio_path(audio_id, STORAGE_DIR) or recorded_audio_path(audio_id)
    if path.is_symlink() or not path.is_file():
        return _error(
            404, "not_found", "Fichier audio introuvable.", "ملف الصوت غير موجود."
        )
    return FileResponse(
        path, media_type=ai_tts.media_type(path), filename=f"{audio_id}{path.suffix}"
    )
