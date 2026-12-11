"""AI test page (dev tool, not the product UI): try the assistant by text or voice, and the translation.

    cd backend
    .venv/bin/python scripts/ai_playground.py
    -> open http://localhost:8001  (use localhost: browsers only allow the mic on localhost or https)

Uses data/procedures/*.json if present, otherwise the fictional test catalog. Port 8001 so it never
collides with the real backend on 8000.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

from app.ai.settings import load_dotenv  # noqa: E402

load_dotenv(BACKEND / ".env")

import uvicorn  # noqa: E402
from fastapi import FastAPI, File, Form, UploadFile  # noqa: E402
from fastapi import HTTPException  # noqa: E402
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, StreamingResponse  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from app.ai import (  # noqa: E402
    AiModuleError, AiSettings, all_labels, ask_audio, ask_text, audio_path, load_catalog, make_azure_speech,
    make_client, make_elevenlabs_speech, synthesize, translate_note,
)
from app.ai.errors import demo_unavailable  # noqa: E402
from app.ai.tts import audio_id_for, media_type, open_pending_stream, pcm_from_cache, prepare_stream  # noqa: E402
from fastapi.responses import Response  # noqa: E402

settings = AiSettings.from_env()
client = make_client(settings)
azure = make_azure_speech(settings)
eleven = make_elevenlabs_speech(settings)
real = BACKEND / "data" / "procedures"
CATALOG_DIR = real if any(real.glob("*.json")) else BACKEND / "tests" / "fixtures" / "procedures"
CATALOG = load_catalog(CATALOG_DIR)
PAGE = (Path(__file__).parent / "ai_playground.html").read_text(encoding="utf-8")

app = FastAPI(title="SAHLA AI playground")
ANSWER_CACHE: dict = {}  # test page only, in memory: cleared when the page server restarts


@app.exception_handler(AiModuleError)
async def ai_error(_, exc: AiModuleError):
    return JSONResponse(exc.to_error_body() | {"detail": exc.detail}, status_code=exc.http_status)


class AskIn(BaseModel):
    question: str
    language_hint: str | None = None


class NoteIn(BaseModel):
    note: str


class TtsIn(BaseModel):
    text: str
    language: str


def _need_client():
    if client is None:
        raise demo_unavailable("no GEMINI_API_KEY in backend/.env")


@app.get("/", response_class=HTMLResponse)
def page():
    return PAGE


@app.get("/info")
def info():
    tts_name = (f"Azure {azure.voice_for('darija')}" if azure else f"ElevenLabs {eleven.voice_for('darija')}" if eleven
                else "browser voice (no AZURE_SPEECH_KEY / ELEVENLABS_API_KEY)")
    return {"tts": tts_name,
            "text_first": client.text_first if client else None,
            "model": settings.model, "fallback": (client.fallback_models + ([f"groq {client.backup.model}"] if client.backup else [])) if client else [], "thinking": settings.thinking_level, "live": client is not None,
            "catalog": [p["id"] for p in CATALOG], "fictional_catalog": "fixtures" in CATALOG_DIR.parts}


@app.post("/ask")
def ask(body: AskIn):
    _need_client()
    key = (body.question.strip().casefold(), body.language_hint or "")
    if key in ANSWER_CACHE:  # free plan = 20 requests/day/model: never pay twice for the same question
        return ANSWER_CACHE[key] | {"seconds": 0.0, "model": "cache (same question already asked)"}
    t = time.monotonic()
    a = ask_text(body.question, CATALOG, client, language_hint=body.language_hint or None)
    result = a.model_dump() | {"seconds": round(time.monotonic() - t, 1), "model": client.last_model}
    ANSWER_CACHE[key] = result
    return result


@app.post("/ask-audio")
async def ask_voice(audio: UploadFile = File(...), language_hint: str = Form("")):
    _need_client()
    data = await audio.read()
    t = time.monotonic()
    a = ask_audio(data, audio.content_type or "", CATALOG, client, language_hint=language_hint or None)
    return a.model_dump() | {"seconds": round(time.monotonic() - t, 1), "model": client.last_model}


@app.post("/translate")
def translate(body: NoteIn):
    _need_client()
    t = time.monotonic()
    return translate_note(body.note, client, glossary=all_labels(CATALOG)) | {"seconds": round(time.monotonic() - t, 1)}


@app.post("/tts")
def tts(body: TtsIn):
    """Same as the product's POST /tts: audio_url, or null -> the page uses the browser voice.
    With ElevenLabs (and no Azure) the url comes back at once and GET /audio streams the voice."""
    t = time.monotonic()
    if eleven and not azure:
        url = prepare_stream(body.text, body.language, settings.storage_dir, eleven)
        if url:
            return {"audio_url": url, "voice": f"ElevenLabs {eleven.voice_for(body.language)} (streamed)",
                    "seconds": round(time.monotonic() - t, 1)}
    url = synthesize(body.text, body.language, client, settings.storage_dir, azure=azure, elevenlabs=eleven)
    voice = None
    if url:  # which provider made it: the cache id tells (same hash as tts.synthesize)
        for name, prov in (("Azure", azure), ("ElevenLabs", eleven)):
            if prov and url.endswith(audio_id_for(body.text.strip(), body.language, f"{name.lower()}:{prov.voice_for(body.language)}")):
                voice = f"{name} {prov.voice_for(body.language)}"
        voice = voice or "Gemini TTS"
    return {"audio_url": url, "voice": voice, "seconds": round(time.monotonic() - t, 1)}


@app.get("/audio/{audio_id}")
def audio(audio_id: str):
    path = audio_path(audio_id, settings.storage_dir)
    if path is not None:
        return FileResponse(path, media_type=media_type(path))
    try:
        chunks = open_pending_stream(audio_id, settings.storage_dir, eleven)
    except AiModuleError as exc:
        return JSONResponse(exc.to_error_body(), status_code=502)  # the page falls back to the browser voice
    if chunks is None:
        raise HTTPException(404)
    return StreamingResponse(chunks, media_type="audio/mpeg")


@app.get("/audio/{audio_id}/pcm")
def audio_pcm(audio_id: str):
    """Raw PCM pieces for the page's Web Audio player: sound starts with the first piece (~1 s), in every browser."""
    cached = pcm_from_cache(audio_id, settings.storage_dir)
    if cached is not None:
        return Response(cached, media_type="application/octet-stream")
    try:
        chunks = open_pending_stream(audio_id, settings.storage_dir, eleven, pcm=True)
    except AiModuleError as exc:
        return JSONResponse(exc.to_error_body(), status_code=502)
    if chunks is None:
        raise HTTPException(404)
    return StreamingResponse(chunks, media_type="application/octet-stream")


if __name__ == "__main__":
    print(f"SAHLA AI playground: http://localhost:8001   model={settings.model}  catalog={[p['id'] for p in CATALOG]}")
    uvicorn.run(app, host="127.0.0.1", port=8001, log_level="warning")
