# AI module (P2)

Plain Python functions. The backend routers call them; they never touch HTTP or the database.
Output shapes follow `contract/openapi.yaml`.

| Endpoint | Call |
|---|---|
| `POST /assistant/ask` | `ask_text(question, catalog, client, language_hint=, procedure_id=)` → `AssistantAnswer` |
| `POST /assistant/ask-audio` | `ask_audio(audio_bytes, content_type, catalog, client, language_hint=, procedure_id=)` → `AssistantAnswer` (with `transcript`) |
| `want_audio` / `POST /tts` | `synthesize(text, language, client, settings.storage_dir)` → `"/audio/<id>"` or `None` |
| `GET /audio/{id}` | `audio_path(audio_id, settings.storage_dir)` → `Path` or `None` (→ 404). Serve as `audio/wav`. |
| `POST /officer/.../missing-list` | `translate_note(note_fr, client, glossary=all_labels([procedure]))` → `{fr, ar, darija}` |

Setup, once at startup:
```python
from app.ai import AiSettings, make_client, load_catalog
settings = AiSettings.from_env()
client = make_client(settings)          # None in demo mode
catalog = load_catalog("data/procedures")
```

Demo mode (`client is None`):
- text question → `recorded_answer(question, settings.demo_dir)` (raises 409 if the question was not recorded);
- voice question → raise `demo_unavailable()` from `app.ai.errors` (409);
- `synthesize` returns `None` unless the audio is already cached; `translate_note` returns French in every language.

Errors: every function raises `AiModuleError`. Return `e.to_error_body()` with status `e.http_status`.

Rules enforced in code, not trusted to the model: cited requirement ids not in the catalog are removed; no valid procedure → `out_of_scope`;
out of scope → the fixed "ask at the counter" text from `messages.py`; translations that change a number or a document name fall back to French.

Try it: test page `scripts/ai_playground.py` → http://localhost:8001 (text, mic, translation), or `scripts/ai_try.py` in the terminal. Tests: `.venv/bin/python -m pytest tests/ai`.
