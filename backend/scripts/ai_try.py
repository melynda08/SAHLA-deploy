"""Try the AI module by hand, with a real Gemini call.

    cd backend
    export GEMINI_API_KEY=...            # never commit it
    .venv/bin/python scripts/ai_try.py "wach lazem bach ndir auto-entrepreneur?"
    .venv/bin/python scripts/ai_try.py --audio ~/Downloads/voice.ogg      # WhatsApp voice notes are .ogg
    .venv/bin/python scripts/ai_try.py --translate "Il manque le Document fictif A, revenez sous 15 jours."
    .venv/bin/python scripts/ai_try.py "..." --tts                         # needs GEMINI_TTS_MODEL

Uses data/procedures/*.json if present, otherwise the fictional test catalog.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import sys
import time
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

from app.ai.settings import load_dotenv  # noqa: E402

load_dotenv(BACKEND / ".env")
from app.ai import AiModuleError, AiSettings, all_labels, ask_audio, ask_text, load_catalog, make_client, synthesize, translate_note  # noqa: E402

AUDIO_MIME = {".ogg": "audio/ogg", ".opus": "audio/ogg", ".webm": "audio/webm", ".m4a": "audio/mp4",
              ".mp4": "audio/mp4", ".mp3": "audio/mpeg", ".wav": "audio/wav"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="?")
    ap.add_argument("--audio", type=Path)
    ap.add_argument("--translate")
    ap.add_argument("--lang", choices=["fr", "ar", "darija"])
    ap.add_argument("--procedure")
    ap.add_argument("--tts", action="store_true")
    args = ap.parse_args()

    settings = AiSettings.from_env()
    client = make_client(settings)
    if client is None:
        print("No GEMINI_API_KEY (or DEMO_MODE=true): set the key to try live calls.", file=sys.stderr)
        return 2

    real = BACKEND / "data" / "procedures"
    catalog = load_catalog(real) if any(real.glob("*.json")) else load_catalog(BACKEND / "tests" / "fixtures" / "procedures")
    print(f"model={settings.model}  catalog={[p['id'] for p in catalog]}", file=sys.stderr)

    started = time.monotonic()
    try:
        if args.translate:
            result = translate_note(args.translate, client, glossary=all_labels(catalog))
        elif args.audio:
            mime = AUDIO_MIME.get(args.audio.suffix.lower()) or mimetypes.guess_type(args.audio.name)[0] or ""
            result = ask_audio(args.audio.read_bytes(), mime, catalog, client,
                               language_hint=args.lang, procedure_id=args.procedure).model_dump()
        elif args.question:
            result = ask_text(args.question, catalog, client, language_hint=args.lang,
                              procedure_id=args.procedure).model_dump()
        else:
            ap.print_help()
            return 1
    except AiModuleError as exc:
        print(f"AI error: {exc.code} (http {exc.http_status}, retryable={exc.retryable}) {exc.detail}", file=sys.stderr)
        return 1

    if args.tts and isinstance(result, dict) and result.get("answer"):
        result["audio_url"] = synthesize(result["answer"], result["answer_language"], client, settings.storage_dir)
        if result["audio_url"]:
            print(f"audio: {settings.storage_dir / 'audio' / (result['audio_url'].rsplit('/', 1)[1] + '.wav')}", file=sys.stderr)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"({time.monotonic() - started:.1f} s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
