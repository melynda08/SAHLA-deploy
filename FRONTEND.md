# SAHLA — Frontend spec

Read `SPEC.md` first. You talk to the backend ONLY through `contract/openapi.yaml`.
Start against the Prism mock (see `contract/README.md`) and switch to the real backend endpoint by endpoint.

## 1. Stack
- Next.js (App Router) + TypeScript, Tailwind CSS + shadcn/ui, lucide icons.
- **API types generated from the contract** (`openapi-typescript`) + a thin client (`openapi-fetch`).
  No hand-written API types.
- next-intl for `fr` / `ar` (RTL). Darija content comes from the backend (`LocalizedText.darija`);
  the UI chrome uses `ar` when the user picks Darija.
- `qrcode.react` (show the QR), `@yudiel/react-qr-scanner` or `html5-qrcode` (officer scan),
  MediaRecorder (voice), `react-signature-canvas` (P1).
- Vitest + Testing Library for component tests, Playwright for the 2 demo journeys.

## 2. Environment
```
NEXT_PUBLIC_API_BASE_URL=http://localhost:4010          # Prism mock
# NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1 # real backend
```

## 3. Screens

### Citizen (mobile-first, also used on the kiosk)
1. **Home / language** — 3 big buttons: Français, العربية, الدارجة (each speaks its name when tapped).
2. **Ask** — big mic button (push to talk) + text field. Shows the transcript and the answer as subtitles,
   plays `audio_url` (fallback `speechSynthesis`), and shows the cited requirements as cards with their
   source and a "to verify" badge when `status = to_verify`. `out_of_scope` → "Ask at the counter" card.
   **Demo questions**: in demo mode, or after a 409 / 502 / 504 on a question, show them as big buttons
   (`GET /demo/questions` → `POST /assistant/ask-demo`). Their answers always show a "pre-recorded" badge
   (`demo: true`).
3. **Choose procedure** → **Start my file** (name in Latin, optional Arabic) → `POST /cases`.
   Store `case_code` + `case_token` in localStorage; send `X-Case-Token` on every case call.
4. **My documents**
   - Requirement checklist on top (from `GET /procedures/{id}`), each line showing its verdict state.
   - Add a document: camera or file, 1–10 pages per document ("these pages belong together").
   - Each document: thumbnail(s), progress `uploading → analyzing → done/failed`, Retry button.
   - Upload with `POST /documents`, then `POST /analyze`. **Max 3 analyses in parallel.**
     After each analysis, refetch `GET /cases/{code}`.
   - Compress images on the client before upload (max 2000 px, JPEG ~0.85); PDFs as-is.
   - "Try with demo documents" button → `GET /demo/documents` → `POST /documents/demo`.
5. **Verdict** — only final when `verdict.pending_documents == 0`.
   - Each `VerdictItem` with its `message` in the chosen language, an icon per result
     (ok ✓, missing, expired, too_old, unreadable, needs_human_check = "the officer will check").
   - 🔊 button reads the whole list aloud (`POST /tts`).
6. **Dossier wajed** — when `can_issue_qr`: `POST /qr`, show a big QR code of `payload` + the `case_code`
   in large text (for manual entry) + "show this at the counter".
7. **Officer's list** — when `missing_list` is set (status `sent_back`): one clear list, note in the
   citizen's language, 🔊 read aloud, original French below.
8. (P1) **Reminders** — `GET /deadlines`, "Add to my calendar" downloads `/deadlines/{id}/ics`.
9. (P1) **Signature** — canvas → PNG → `POST /signature`.

### Officer (desktop-first)
1. **Login** → store token in memory (sessionStorage at most).
2. **Scan** — camera QR scan of `SAHLA:<case_code>` or manual code entry.
3. **Case view** (`GET /officer/cases/{code}`): two columns
   - left: requirements with sources; right: the documents, extracted fields, dates, verdict per item;
   - `needs_human_check` items highlighted with their reasons in plain words (e.g. `name_variant` →
     "the name is spelled differently on this paper: Fatma / Fatima").
4. Actions: **Validate** (`POST /validate`) or **Send missing list** (select requirements + free text +
   note in French → preview → `POST /missing-list`).

## 4. Kiosk mode (`?kiosk=1` or a toggle)
- Large text (base 20 px+), high contrast, big touch targets (min 56 px), no hover-only interactions.
- **Subtitles**: everything spoken is also shown as text, always.
- **Read aloud** button on every screen.
- **Screen-reader friendly**: semantic HTML, labels on every control, focus order, `aria-live` for
  verdict and answer updates. Test with TalkBack (Android) and NVDA or VoiceOver.
- Auto-reset to the home screen after 2 minutes of inactivity, and **clear the case token** (shared device).

## 5. States and errors
- Every screen has loading, empty and error states. Errors show `error.message` in the chosen language;
  Retry only when `retryable`.
- Demo mode: banner from `GET /health` (`demo_mode`) — "Demo mode — pre-recorded AI responses".
  On 409 `demo_mode_live_unavailable`, show that message and offer the demo documents (My documents) or the
  demo questions (Ask).
- Weak network: per-file progress and Retry; never lose already uploaded documents.

## 6. Design
- Calm, trustworthy, institutional but modern. Not a generic chatbot look.
- RTL correct everywhere for `ar`/Darija (logical CSS properties: `ms-`, `me-`, `ps-`, `pe-`).
- Icons + short sentences; colors never carry meaning alone (always an icon + text).

## 7. Tests
- Components: verdict rendering per result, language switch + RTL, max 3 parallel analyses, retry of one
  failed document, QR shown only when `can_issue_qr`.
- Playwright on the mock: citizen journey (ask → case → demo documents → verdict → QR) and officer journey
  (login → manual code → case view → missing list).

## 8. Order of work (Friday)
1. App shell, i18n + RTL, generated API client, `/health` banner, language screen.
2. Case creation + documents screen with demo documents (on the mock).
3. Verdict + QR screens.
4. Officer: login, manual code, case view, missing list; then QR scan.
5. Ask screen: text, then voice, then audio playback.
6. Kiosk mode polish; P1 screens.
