# SAHLA — API contract

`openapi.yaml` is the **single source of truth** between backend and frontend.
Backend and frontend work in parallel against it from Friday morning.

## Owner and change process
- **Owner:** Moncef. Nobody changes the contract without the owner's OK.
- **Freeze:** Thursday night, version `1.0.0`. After the freeze:
  1. Propose the change in the Discord thread (what, why, which screens/endpoints are affected).
  2. The owner edits `openapi.yaml`, bumps `info.version` (`1.0.1` for an addition, `1.1.0` for a breaking
     change), and posts "contract v1.x.y" in Discord.
  3. Frontend regenerates types; backend updates its models. Both say "done" in the thread.
- **Additive changes only during the hackathon** (new optional field, new endpoint). No renames, no removed
  fields. If something must change shape, add a new field and leave the old one.

## Validate the contract
```bash
pip install openapi-spec-validator
openapi-spec-validator contract/openapi.yaml
```

## Frontend: mock server and types
```bash
# mock server on http://localhost:4010, realistic responses from the schemas/examples
npx @stoplight/prism-cli mock contract/openapi.yaml -p 4010

# TypeScript types generated from the contract (never write API types by hand)
npx openapi-typescript contract/openapi.yaml -o frontend/src/api/schema.ts
```
Set `NEXT_PUBLIC_API_BASE_URL=http://localhost:4010` to use the mock, then switch to
`http://localhost:8000/api/v1` when the backend endpoint is ready.

## Backend: conformance check
```bash
# run against the live backend; fails on any response that doesn't match the contract
pip install schemathesis
schemathesis run contract/openapi.yaml --url http://localhost:8000/api/v1 --checks all
```
Run it before saying an endpoint is "ready".

## Conventions
- JSON, `snake_case` fields, UTC ISO 8601 date-times, `YYYY-MM-DD` dates.
- Every user-facing text is a `LocalizedText` (`fr`, `ar`, optional `darija`). The frontend picks the
  language; it never translates.
- Every error is `{ "error": { code, message: LocalizedText, retryable, details } }`.
  The frontend shows `message` and offers Retry when `retryable` is true.
- Citizen routes need `X-Case-Token`; officer routes need `Authorization: Bearer`.
- Nullable fields are always present (value `null`), never omitted.

## Endpoint status board
Keep this table up to date (backend owner ticks when the endpoint passes schemathesis).

| Endpoint | P | Backend ready | Frontend wired |
|---|---|---|---|
| GET /health | P0 | ☐ | ☐ |
| GET /procedures, GET /procedures/{id} | P0 | ☐ | ☐ |
| POST /assistant/ask, /assistant/ask-audio | P0 | ☐ | ☐ |
| GET /demo/questions, POST /assistant/ask-demo (v1.0.1) | P0 | ☐ | ☐ |
| ReasonCode `checked_at_counter` (v1.0.2) | P0 | ☐ | ☐ |
| POST /tts, GET /audio/{id} | P0 | ☐ | ☐ |
| POST /cases, GET/DELETE /cases/{code} | P0 | ☐ | ☐ |
| POST /cases/{code}/documents, /documents/demo, GET /demo/documents | P0 | ☐ | ☐ |
| POST /cases/{code}/documents/{id}/analyze, DELETE document | P0 | ☐ | ☐ |
| POST /cases/{code}/qr | P0 | ☐ | ☐ |
| POST /auth/login | P0 | ☐ | ☐ |
| GET /officer/cases/{code}, POST missing-list, POST validate | P0 | ☐ | ☐ |
| GET /deadlines, GET /deadlines/{id}/ics | P1 | ☐ | ☐ |
| POST /cases/{code}/signature | P1 | ☐ | ☐ |
