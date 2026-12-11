# SPEC — SAHLA: a Darija-speaking AI assistant for administrative files

> Hackathon "AI for a Better Algeria — AI for Better Public Service" (Maystro Services, under the
> patronage of the Ministry of Knowledge Economy, Startups and Micro-enterprises and the Ministry of
> Vocational Training and Education). Version 1 — 10 December 2026.
>
> This file is the shared product spec. Read it first, then:
> - `BACKEND.md` — backend spec
> - `FRONTEND.md` — frontend spec
> - `contract/openapi.yaml` — **the API contract between backend and frontend (source of truth)**

## 1. Problem

People lose a whole day at the baladia or the tax office because a paper is missing, expired, or a name
is spelled differently from one document to another. Each counter asks for something different. Some
people can't read the forms, or have a disability that makes the process even harder.

## 2. What SAHLA does

**Citizen** (at home on their phone, or on a kiosk in the office):
1. Asks in Darija, Arabic or French, by voice or text: "wach lazem bach ndir auto-entrepreneur?"
   → gets the **exact official list** of documents for that procedure, with the source of each item.
2. Photographs their papers → the AI reads them and the code checks what is **missing, expired or
   mismatched** (e.g. name spelled differently on two documents).
3. When the file is complete, leaves with a **QR code: "Dossier wajed"**.
4. Can subscribe to **reminders before tax deadlines**.

**Employee (officer):**
1. Scans the citizen's QR code.
2. Sees a file that is **already checked**: each document, what was extracted, what passed, what needs a
   human look.
3. Sees **what the official requirements really are**, with their source.
4. If something is missing, sends **one complete list** of everything missing, so the citizen only comes
   back once.

**Kiosk mode:** voice, large text, subtitles of everything spoken (deaf users), screen-reader-friendly
mode (blind users), document scan with the kiosk camera, on-screen signature.

**Starting scope:** auto-entrepreneur procedures (ANAE, DGI, CASNOS). Later: baladia, La Poste, CNR,
passports, each added as **configuration, not code**.

## 3. Scope for the hackathon (build until Friday evening)

### P0 — must work in the demo
- Procedures catalog: 2–3 auto-entrepreneur procedures, loaded from verified configuration files (see 4).
- Assistant: text + voice question → answer grounded ONLY on the catalog, with sources; answer read aloud;
  every spoken answer also displayed as text (subtitles).
- Document check: upload photos/PDF → AI extraction → completeness verdict computed in code
  (missing / expired / name mismatch / unreadable / needs human check).
- QR code "Dossier wajed" for a complete file.
- Officer screen: login, scan QR (or type the code), see the checked file and the official requirements,
  send one complete "missing items" list.
- Kiosk mode: large text, high contrast, subtitles, read-aloud.
- Demo mode (see 7).

### P1 — only if P0 is done and tested
- Tax deadline reminders (in-app list + `.ics` calendar file).
- On-screen signature (saved as an image attached to the case).
- Screen-reader-friendly mode audited with TalkBack / NVDA.

### Out of scope
Real connection to ANAE / DGI / CASNOS / baladia systems, online submission of the file, payments,
SMS sending, accounts for citizens (a case is identified by its code), native mobile app,
legal advice, any decision on eligibility.

## 4. Official requirements — the most important data

- Each procedure is one JSON file in `backend/data/procedures/<procedure_id>.json`
  (schema in `contract/openapi.yaml` → `Procedure`).
- **Every requirement item must have a `source`** (URL or official document reference + date consulted)
  and a `verified_by` field (the team member who checked it). Items without a verified source are marked
  `status: "to_verify"` and are shown in the UI with a "to verify" badge.
- **Nobody, human or AI agent, writes requirements from memory.** The lists are gathered on Friday morning
  from official sources (ANAE, DGI, CASNOS). Until then, the files contain clearly fictional placeholder
  items marked `to_verify`.
- The AI assistant may only answer from these files. If the answer is not in them, it says so and suggests
  asking at the counter.

## 5. Principles

1. **The AI reads and explains; the code decides.** The AI extracts what is written on documents and
   understands the citizen's question. Whether a file is complete is computed by deterministic code from
   the configuration.
2. **Never guess.** Unreadable document, ambiguous date, name that isn't an exact match after normalization
   (even a known variant like "Fatma" / "Fatima") → `needs_human_check`, shown to the officer. Never silently accepted, never silently rejected.
3. **Honest about data.** Simulated or unverified data is labeled in the UI and in the code.
4. **Accessible by default.** Everything spoken is also written; everything written can be read aloud.
5. **Data minimization.** ID numbers are never stored; document images are deleted after the case is closed
   (demo: after 24 h). The QR code contains only a random case token, never personal data.
6. **Conditions are not documents.** An eligibility condition (age, nationality, eligible activity) is never
   asked as an upload and never decided by SAHLA: it is shown as "checked at the counter"
   (`checked_at_counter`), never blocking.
7. **AI providers.** Gemini reads documents and voice questions. If their keys are set: typed questions and
   officer-note translations go to Groq first (Gemini as backup), and answers are read aloud by Azure or
   ElevenLabs. Only the question or answer text goes to Groq/Azure/ElevenLabs, never document images.

## 6. Users and roles

| Role | How they access | Can do |
|---|---|---|
| `citizen` | No account. A case is created on the device; the case token is kept in the browser and in the QR code. | Ask, upload, see verdict, get QR |
| `officer` | Login (seeded demo accounts) | Open a case by token, see checked file, send missing list |

## 7. Demo mode

- On when `GEMINI_API_KEY` is missing or `DEMO_MODE=true`. A visible banner says
  "Demo mode — pre-recorded AI responses".
- Demo documents (fictional citizen, watermarked "SPECIMEN — DEMO") live on the server with IDs and are attached
  to a case by ID. Their AI responses are pre-recorded from a real Gemini call (`make demo-record`).
- In demo mode, every live AI call (a user's own file, a text or a voice question) returns "Live AI analysis
  unavailable in demo mode", never a verdict or an invented answer. The UI then offers the demo documents and
  the **demo questions**.
- Demo questions: real Darija voice questions recorded by the team. Their answers are pre-recorded from a
  real Gemini call (`make demo-record`) and always shown with a "pre-recorded" label. They also work outside
  demo mode, as a fallback if the network fails during the pitch.

## 8. Demo scenario (3 minutes)

1. Kiosk, Darija voice: "wach lazem bach ndir auto-entrepreneur?" → the list appears, spoken and subtitled,
   with sources. If the network fails: the same question from the demo questions, labeled "pre-recorded".
2. Citizen photographs 4 documents → verdict: one document **expired**, the name is written "Fatma" on one
   paper and "Fatima" on another → flagged for the officer as a name variant (`name_variant`), not blocking.
3. Citizen replaces the expired document → "Dossier wajed" → QR code.
4. Officer scans the QR code → sees the checked file, the official requirement list with sources, and the
   name flag → validates.
5. Second case: something missing → officer sends **one complete list** → the citizen sees it in Darija,
   read aloud.
6. (P1) Citizen subscribes to the next tax deadline reminder.

## 9. Team plan (until Saturday)

1. Thursday night: everyone OK or feedback; roles split; **contract frozen** (see `contract/README.md`).
2. Friday morning: gather and verify official lists (ANAE, DGI, CASNOS) with sources → procedure JSON files.
   Backend and frontend start in parallel on the frozen contract (frontend uses the mock server).
3. Friday: build and test P0 (document check, QR code, officer screen), then P1 (reminders).
4. Friday evening: slides, rehearse the 3-minute pitch twice.
5. Saturday morning: final test on the real devices, backup video, be early.

## 10. Non-negotiable rules

- Never fake an AI call, an official requirement, an integration or a partnership.
- Never present an unverified requirement as official.
- The AI never decides eligibility and never gives legal advice; it checks documents against the listed
  requirements and explains.
- Never store ID numbers. Never put personal data in a QR code.
- If you're unsure about an official rule, mark it `to_verify` and ask the team.
