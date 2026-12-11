# Document extraction (Person 3: Imene)

Document files + procedure -> `Extraction` (contract). The AI only reads; `app/rules/` decides.

## Interface used by the analyze route
```python
from app.ai.extract_document import ExtractionProvider, DemoExtractionProvider

provider = ExtractionProvider()          # live Gemini
raw = await provider.extract_document(files=[Path, ...], procedure=procedure_dict)
```
Returns a dict with `document_type, readable, unreadable_reason, name_on_document_raw, issue_date_raw,
expiry_date_raw, issuing_authority, fields[{key,value}], handwritten, confidence`.
No `*_iso` dates: `rules/dates.py` computes them.

Errors: `TimeoutError` -> 504 `ai_timeout`; `pydantic.ValidationError` (after one retry) -> 502
`ai_invalid_response`; anything else (`ExtractionUnavailableError` when no key/model, unsupported file) ->
502 `ai_unavailable`.

## Wiring (main.py, owned by Person 1)
```python
from app.ai.extract_document import DemoExtractionProvider, ExtractionProvider
app.state.extraction_provider = DemoExtractionProvider() if is_demo_mode() else ExtractionProvider()
```

## What it does
- All pages of one document in ONE Gemini call (`extraction_gemini.generate_json`, 40 s, one retry on 429/5xx).
- Prompt `prompts/extract_document_v1.txt` gets the procedure's `document_type`s, labels and `required_fields`.
- Structured JSON output; validated with Pydantic; unknown type -> `other`; unknown field key -> `other`.
- Photos: EXIF rotation fixed, max 2000 px, re-encoded JPEG (drops GPS/EXIF). PDFs sent as-is.
- ID numbers: prompt asks `[REDACTED]`; code also masks ID-like keys and 8+ digit sequences
  (Arabic-Indic digits too). Dates like `15/03/2019` are kept.
- Cache: SHA-256 of the ordered file hashes (+ procedure id + prompt version), in memory, expires after
  `CASE_TTL_HOURS`. Concurrent identical requests make one call. Failures are not cached.
- Demo: `scripts/demo_record_documents.py` saves real answers to `data/demo/responses/<id>.json`
  (`kind: document_extraction`, model, date, file hashes). `DemoExtractionProvider` replays them by file
  hash, offline; unknown files raise `DemoRecordingMissingError` (never a made-up result).

## Temporary
`extraction_gemini.py` stands in for Hana's `gemini_client.py`. When hers is merged, make
`generate_json` call it; nothing else changes.
