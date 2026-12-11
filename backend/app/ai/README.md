# AI module (P2)

Plain Python functions. The backend routers call them; they never touch HTTP or the database.
Output shapes follow `contract/openapi.yaml`.

| Endpoint | Call |
|---|---|
| `POST /assistant/ask` | `ask_text(question, catalog, client, language_hint=, procedure_id=)` → `AssistantAnswer` |
| `POST /assistant/ask-audio` | `ask_audio(audio_bytes, content_type, catalog, client, language_hint=, procedure_id=)` → `AssistantAnswer` (with `transcript`) |
| `want_audio` / `POST /tts` | `synthesize(text, language, client, settings.storage_dir, azure=make_azure_speech(settings), elevenlabs=make_elevenlabs_speech(settings))` → `"/audio/<id>"` or `None` (→ browser speechSynthesis) |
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
- `synthesize` returns `None` unless the audio is already cached (Azure TTS does not depend on demo mode: it still works if the key is set); `translate_note` returns French in every language.

Errors: every function raises `AiModuleError`. Return `e.to_error_body()` with status `e.http_status`.

Rules enforced in code, not trusted to the model: cited requirement ids not in the catalog are removed; no valid procedure → `out_of_scope`;
out of scope → the fixed "ask at the counter" text from `messages.py`; translations that change a number or a document name fall back to French.

Try it: test page `scripts/ai_playground.py` → http://localhost:8001 (text, mic, translation), or `scripts/ai_try.py` in the terminal. Tests: `.venv/bin/python -m pytest tests/ai`.

## Voice (read-aloud)
Order: **Azure AI Speech** Algerian voice `ar-DZ-AminaNeural` (fr: `fr-FR-DeniseNeural`) if `AZURE_SPEECH_KEY` + `AZURE_SPEECH_REGION` are set →
**ElevenLabs** (voice "Roger", model `eleven_v4`, chosen by the team) if `ELEVENLABS_API_KEY` is set (free plan: 10,000 characters/month) →
Gemini TTS if `GEMINI_TTS_MODEL` is set → `None`, and the frontend uses the browser voice. Audio is cached in `STORAGE_DIR/audio/`.
**Fastest (recommended for the routes):** `prepare_stream(text, language, storage_dir, elevenlabs)` returns the `audio_url` at once;
in `GET /audio/{id}`: serve `audio_path(...)` with `media_type(path)` if cached, else `open_pending_stream(...)` as a
`StreamingResponse(media_type="audio/mpeg")` (502 on `AiModuleError` → the frontend uses speechSynthesis on audio error).
Sound starts after ~1 s instead of ~5 s; the second play is instant from the cache. See `scripts/ai_playground.py`.
Change voices with `AZURE_VOICE_DARIJA`, `AZURE_VOICE_AR`, `AZURE_VOICE_FR` (e.g. `ar-DZ-IsmaelNeural`, male).

## Gemini model fallback
`GEMINI_FALLBACK_MODEL` (comma-separated, default `gemini-3.5-flash-lite,gemini-3.6-flash`): when the main model is slow
(it gets 40 % of the timeout, min 10 s), overloaded or out of quota, the next model answers at once. A model out of daily quota
is skipped for an hour. Free plan = 20 requests/day per model and project: keep an unused key for the demo.

## Groq
With `GROQ_API_KEY` set, **typed questions and translations go to Groq first** (fast, higher free limits), Gemini is their
backup (`AI_TEXT_FIRST=gemini` to swap). **Voice questions go to Gemini first** (better Darija understanding).
If every Gemini model fails (overloaded / out of quota): text questions and translations go to
Groq `openai/gpt-oss-120b` (~1.3 s, override with `GROQ_MODEL`), voice questions are transcribed with Groq Whisper then answered
as text. For the next 60 s requests go straight to Groq. Same guardrails (`finalize`) apply to every model.
