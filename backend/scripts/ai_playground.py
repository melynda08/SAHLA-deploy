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
from fastapi.responses import HTMLResponse, JSONResponse  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from app.ai import AiModuleError, AiSettings, all_labels, ask_audio, ask_text, load_catalog, make_client, translate_note  # noqa: E402
from app.ai.errors import demo_unavailable  # noqa: E402

settings = AiSettings.from_env()
client = make_client(settings)
real = BACKEND / "data" / "procedures"
CATALOG_DIR = real if any(real.glob("*.json")) else BACKEND / "tests" / "fixtures" / "procedures"
CATALOG = load_catalog(CATALOG_DIR)
PAGE = (Path(__file__).parent / "ai_playground.html").read_text(encoding="utf-8")

app = FastAPI(title="SAHLA AI playground")


@app.exception_handler(AiModuleError)
async def ai_error(_, exc: AiModuleError):
    return JSONResponse(exc.to_error_body() | {"detail": exc.detail}, status_code=exc.http_status)


class AskIn(BaseModel):
    question: str
    language_hint: str | None = None


class NoteIn(BaseModel):
    note: str


def _need_client():
    if client is None:
        raise demo_unavailable("no GEMINI_API_KEY in backend/.env")


@app.get("/", response_class=HTMLResponse)
def page():
    return PAGE


@app.get("/info")
def info():
    return {"model": settings.model, "fallback": settings.fallback_model, "thinking": settings.thinking_level, "live": client is not None,
            "catalog": [p["id"] for p in CATALOG], "fictional_catalog": "fixtures" in CATALOG_DIR.parts}


@app.post("/ask")
def ask(body: AskIn):
    _need_client()
    t = time.monotonic()
    a = ask_text(body.question, CATALOG, client, language_hint=body.language_hint or None)
    return a.model_dump() | {"seconds": round(time.monotonic() - t, 1)}


@app.post("/ask-audio")
async def ask_voice(audio: UploadFile = File(...), language_hint: str = Form("")):
    _need_client()
    data = await audio.read()
    t = time.monotonic()
    a = ask_audio(data, audio.content_type or "", CATALOG, client, language_hint=language_hint or None)
    return a.model_dump() | {"seconds": round(time.monotonic() - t, 1)}


@app.post("/translate")
def translate(body: NoteIn):
    _need_client()
    t = time.monotonic()
    return translate_note(body.note, client, glossary=all_labels(CATALOG)) | {"seconds": round(time.monotonic() - t, 1)}


if __name__ == "__main__":
    print(f"SAHLA AI playground: http://localhost:8001   model={settings.model}  catalog={[p['id'] for p in CATALOG]}")
    uvicorn.run(app, host="127.0.0.1", port=8001, log_level="warning")
