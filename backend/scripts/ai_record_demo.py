"""Record real assistant answers for demo mode (backup if the network fails on stage).

    cd backend
    export GEMINI_API_KEY=...
    .venv/bin/python scripts/ai_record_demo.py            # reads data/demo/questions.txt, one question per line

Writes data/demo/responses/assistant.json. Each entry keeps the model name and the date, so the
recording is honest: these are real AI answers (the model that answered is saved), replayed with demo=true
and the demo banner on.
Re-run it after the official procedure JSON files change.
"""
from __future__ import annotations

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

from app.ai.settings import load_dotenv  # noqa: E402

load_dotenv(BACKEND / ".env")
from app.ai import AiSettings, ask_text, load_catalog, make_client  # noqa: E402
from app.ai.assistant import PROMPT_VERSION, normalize_question  # noqa: E402


PAUSE_S = 20


def main() -> int:
    settings = AiSettings.from_env()
    client = make_client(settings)
    if client is None:
        print("Set GEMINI_API_KEY (and DEMO_MODE=false) to record.", file=sys.stderr)
        return 2
    catalog = load_catalog(BACKEND / "data" / "procedures")
    if not catalog:
        print("No data/procedures/*.json yet: record after the official lists are in.", file=sys.stderr)
        return 2
    questions_file = settings.demo_dir / "questions.txt"
    questions = [q.strip() for q in questions_file.read_text(encoding="utf-8").splitlines() if q.strip() and not q.startswith("#")]

    out_path = settings.demo_dir / "responses" / "assistant.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    recorded = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}
    for i, q in enumerate(questions):
        if i:
            time.sleep(PAUSE_S)  # stay under Groq's per-minute limit so the best model answers every question
        answer = ask_text(q, catalog, client)
        recorded[normalize_question(q)] = {
            "question": q,
            "answer": answer.model_dump(exclude={"audio_url", "demo", "transcript"}),
            "model": client.last_model,  # the model that really answered (Groq or a Gemini model)
            "prompt_version": PROMPT_VERSION,
            "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        print(f"✓ {q}\n  → {answer.answer[:100]}")
    out_path.write_text(json.dumps(recorded, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"saved {len(recorded)} answers to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
