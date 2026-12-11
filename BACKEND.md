# SAHLA — Backend spec

Read `SPEC.md` first. The API you expose is defined in `contract/openapi.yaml`: implement it exactly.
If you need a change, follow `contract/README.md`. Do not change the contract yourself.

## 1. Stack
- Python 3.12, **FastAPI**, Pydantic v2, Uvicorn.
- **SQLite** with SQLModel (or SQLAlchemy 2) — one file, `backend/sahla.db`. Postgres-compatible models.
- `google-genai` SDK (Gemini). Model names from env.
- `Pillow` for images, `pypdf` to validate PDFs and count pages (no PDF rendering: PDFs go to Gemini as
  `application/pdf`).
- `python-jose` (JWT) + `passlib[bcrypt]` for officer auth.
- `pytest` + `httpx` for tests, `schemathesis` for contract conformance.

## 2. Layout
```
backend/
  app/
    main.py                 # FastAPI app, CORS, routers, error handlers
    config.py               # env settings
    api/                    # one router per contract tag: procedures, assistant, cases, documents, officer, deadlines
    models/                 # DB models
    schemas/                # Pydantic models = contract schemas (same names, same fields)
    ai/
      gemini_client.py      # single place that calls Gemini: timeouts, retry, JSON validation
      extract_document.py   # document → Extraction
      assistant.py          # question → AssistantAnswer (grounded on catalog)
      translate.py          # officer note fr → ar, darija
      tts.py                # text → audio file (cached)
      prompts/              # prompt templates, versioned
    rules/
      completeness.py       # Verdict computation (pure functions)
      dates.py              # raw date → ISO
      names.py              # name normalization and matching
    storage.py              # local private disk storage (outside any public folder)
    demo/                   # demo mode: recorded responses loader
  data/
    procedures/*.json       # official requirements (see SPEC.md §4)
    deadlines/*.json        # P1
    demo/documents/<id>/    # fictional, watermarked demo files
    demo/questions/<id>.*   # real Darija voice questions recorded by the team
    demo/responses/<id>.json# recorded Gemini responses (demo documents and demo questions)
    demo/audio/             # recorded TTS audio of the demo answers
  scripts/
    demo_record.py          # re-record demo responses with a real Gemini call
    seed.py                 # officer demo accounts
  tests/
```

## 3. Environment (`.env.example`)
```
GEMINI_API_KEY=
GEMINI_MODEL=            # current Gemini Flash model
GEMINI_TTS_MODEL=        # optional; empty → /tts returns audio_url null
GROQ_API_KEY=            # optional; typed questions + translations go to Groq first
ELEVENLABS_API_KEY=      # optional read-aloud voice
AZURE_SPEECH_KEY=        # optional read-aloud voice (Algerian ar-DZ), with AZURE_SPEECH_REGION
AZURE_SPEECH_REGION=
DEMO_MODE=false
JWT_SECRET=change-me
CORS_ORIGINS=http://localhost:3000
STORAGE_DIR=./storage
CASE_TTL_HOURS=24
```
Demo mode is ON if `DEMO_MODE=true` or `GEMINI_API_KEY` is empty.

## 4. AI layer rules
- Every Gemini call goes through `gemini_client.py`: timeout (documents 40 s, audio 30 s, text 20 s),
  one retry with backoff on 429/5xx, structured output with a JSON schema, validation with Pydantic.
  Invalid JSON → one retry → `ai_invalid_response` (502, retryable).
- **Document extraction** (`extract_document.py`): send all files of the document in one call (images
  resized to max 2000 px; PDFs as-is). Inject the procedure's list of `document_type` values and their
  `required_fields` into the prompt. The model returns raw values only: `issue_date_raw`,
  `expiry_date_raw`, `name_on_document_raw`, fields exactly as written. **ISO dates are computed by
  `rules/dates.py`, never by the model.**
- ID numbers (national ID, NIN, social security number) are never returned: the prompt asks to mask them,
  and `extract_document.py` also masks any long digit sequence in `fields` before saving.
- Cache extraction by SHA-256 of the ordered file hashes: re-analyzing returns the cached result.
- **Assistant** (`assistant.py`): the prompt contains ONLY the procedures catalog (JSON) and the question.
  The answer must cite `cited_requirement_ids`; any id not in the catalog is removed in code. If nothing in
  the catalog answers, `out_of_scope = true` and the answer suggests asking at the counter. Answer in the
  question's language (Darija in Arabic script, Arabic, or French). Items with `status: to_verify` are said
  to be "to verify".
- **Voice** (`ask-audio`): send the audio to Gemini, get `transcript` + answer in one call.
  Accept webm/ogg/mp4/mpeg/wav, max 2 MB, max 60 s.
- **TTS** (`tts.py`): first voice whose key is set: Azure (`AZURE_SPEECH_KEY` + `AZURE_SPEECH_REGION`),
  ElevenLabs (`ELEVENLABS_API_KEY`), Gemini (`GEMINI_TTS_MODEL`). Store it under `STORAGE_DIR/audio`
  (`.wav` or `.mp3`), cache by hash of (text, language). None set → `audio_url: null`.
- **Groq** (`groq_client.py`): with `GROQ_API_KEY`, typed questions and translations go to Groq first and
  Gemini is the backup (`AI_TEXT_FIRST=gemini` swaps them). Voice and documents stay on Gemini.
- **Translation** of the officer note: fr → ar and darija. Keep numbers, dates and document names exact;
  if the translation drops or changes one (checked in code by comparing digits and requirement labels),
  return the French text only for that language.

## 5. Completeness rules (`rules/`) — pure, unit-tested, no AI
For each requirement of the procedure, compute a `VerdictItem`:
0. `document_type: eligibility_condition` (a condition, not a document) → `needs_human_check` with
   `checked_at_counter` (+ `requirement_to_verify` if unverified), never blocking. Never sent to extraction.
1. No analyzed document of that `document_type` → `missing` (if `required`).
2. Document not readable → `unreadable`.
3. `must_not_be_expired` and `expiry_date_iso` < today → `expired`.
4. `max_age_days` set and `issue_date_iso` older than that → `too_old`.
5. Then `needs_human_check` (never blocking) with reasons when:
   - a required date can't be parsed (`date_unparseable`) — **never `expired`/`too_old` on a guess**;
   - a `required_fields` key is missing while the document is readable (`required_field_missing`);
   - `confidence` is `low` (`low_confidence`);
   - the name matches a case name only through the variant table, e.g. "Fatma" vs "Fatima" (`name_variant`);
   - the name doesn't match the case name at all (`name_mismatch`);
   - the requirement itself is `to_verify` (`requirement_to_verify`).
6. Otherwise `ok`.
- `complete` = no `missing` / `expired` / `too_old` / `unreadable` on a required item, and
  `pending_documents == 0`. `can_issue_qr = complete`.
- **Dates** (`dates.py`): DD/MM/YYYY assumption; separators `/ - .`; 2- and 4-digit years; Arabic-Indic
  digits; French month names and Algerian Arabic month names (جانفي، فيفري، مارس، أفريل، ماي، جوان، جويلية،
  أوت، سبتمبر، أكتوبر، نوفمبر، ديسمبر). Partial, unparseable or future issue date → `None`.
- **Names** (`names.py`): normalize (lowercase, remove accents and punctuation, collapse spaces), then
  compare as token sets (order-independent) against both `citizen_name_latin` and `citizen_name_arabic`.
  Three outcomes:
  1. exact match with one of the case names after normalization → no reason;
  2. match only through the Arabic ↔ Latin variant table (Fatima/Fatma/فاطمة, Benali/Ben Ali/بن علي,
     Mohamed/Mohammed/Mouhamed/محمد…) → `needs_human_check` with `name_variant`. Two spellings of the same
     name on official papers is exactly what gets a file refused at the counter, so the officer must see it;
  3. no match → `needs_human_check` with `name_mismatch`.

  Neither is blocking. If the citizen gave no Arabic name, an Arabic-only document can only match through
  the table → `name_variant`: the "Start my file" screen should encourage entering the Arabic name.
- Every `VerdictItem.message` is a `LocalizedText` built from templates in `rules/messages.py`
  (fr, ar, darija). No AI involved.

## 6. Cases, tokens, QR
- `case_code`: `SAH-` + 6 chars from an unambiguous alphabet (no 0/O, 1/I). `case_token`: 32 random bytes,
  URL-safe; store only its hash.
- Status transitions: `draft` ↔ `complete` (automatic from the verdict); `complete` → `sent_back` /
  `validated` (officer); adding/removing a document from `complete` or `sent_back` → `draft`.
- QR payload: `SAHLA:<case_code>`. No personal data. `issueQr` returns 409 `case_not_complete` otherwise.
- Expiry: a background task (or a check on each request) deletes files and extracted data of cases older
  than `CASE_TTL_HOURS`.

## 7. Files and validation
- Accept `image/jpeg`, `image/png`, `image/webp`, `application/pdf`; check magic bytes, not only the header.
- Max 10 MB per file, 10 files per document, 15 documents per case, 20 pages per PDF.
- Reject corrupted or encrypted PDFs (`pypdf`) and images Pillow can't open → 415 `corrupted_file`.
- Storage outside any public folder; files are never served to citizens or officers by public URL
  (officer thumbnails go through an authenticated route if needed — add it to the contract first).

## 8. Demo mode
- `GET /demo/documents` lists bundled demo documents. `POST /cases/{code}/documents/demo` attaches one by ID.
- In demo mode, analyzing a demo document returns its recorded response from `data/demo/responses/<id>.json`;
  analyzing a user file, a text question (`/assistant/ask`) or a voice question (`/assistant/ask-audio`)
  returns 409 `demo_mode_live_unavailable`. Responses carry `demo: true` where the contract has the field.
- **Demo questions**: `GET /demo/questions` lists them; `POST /assistant/ask-demo` returns the recorded
  `AssistantAnswer` (`transcript` filled, `demo: true`) from `data/demo/responses/<id>.json`. It never calls
  Gemini, so it works offline, in demo mode and in live mode. `audio_url` points to the recorded TTS audio
  (served by `GET /audio/{id}` from `data/demo/audio/`), or is `null` if none was recorded.
- `scripts/demo_record.py` runs the real calls and saves the responses with the model name and date:
  extraction on each demo document; `ask-audio` on each recorded voice question in `data/demo/questions/`,
  plus TTS of the answer if `GEMINI_TTS_MODEL` is set.
- Demo documents: fictional citizen "Fatima Benali / فاطمة بن علي", fictional authority, every page
  watermarked "SPECIMEN — DEMO". Include one expired document and one with the name written "Fatma Benali".

## 9. Officer auth
- Seeded accounts (`scripts/seed.py`), bcrypt hashes, JWT valid 8 h.
- Every officer action is written to an `audit_log` table (officer, case, action, time).

## 10. Tests (pytest) — required before "ready"
- `rules/`: every `VerdictResult`, every reason code, date parsing cases (incl. Arabic-Indic digits and
  Algerian month names, partial and future dates), name matching (exact match → no reason; known variant
  such as "Fatma" vs "Fatima" → `name_variant`; different names → `name_mismatch`).
- Files: wrong type, fake extension, too large, too many, corrupted PDF, encrypted PDF.
- AI client: timeout, 429 then success, invalid JSON then retry, invalid twice → 502.
- Assistant: unknown `cited_requirement_ids` removed; empty catalog match → `out_of_scope`.
- Demo mode: demo doc → recorded response; demo question → recorded answer with `demo: true`, also with
  the network off; user file, text or voice question → 409; no API key → demo mode on.
- Auth: citizen token required and checked; officer routes reject citizen tokens.
- Contract: `schemathesis run` passes on every P0 endpoint.

## 11. Order of work (Friday)
1. Skeleton: `/health`, error handler matching `Error`, CORS, `/procedures` from JSON files.
2. Cases + upload + demo documents + `rules/` with tests.
3. Extraction with Gemini + cache + demo recording.
4. QR + officer login + officer routes + missing list (translation can start as fr-only).
5. Assistant text, then audio, then TTS, then demo questions (`/demo/questions`, `/assistant/ask-demo`).
6. P1: deadlines + `.ics`, signature.
