# SAHLA Frontend Upgrade — Change Notes

## 0. Adjustments (second round)

- **Palette shifted from teal/blue to dark green**: wave canvas colors, hero shimmer accent, brand-mark gradient, CTA band and page background glows are now green in both themes.
- **Bright-mode contrast**: secondary buttons now have a dark-green border + dark-green label; all text inputs, selects, textareas, the language switch and icon buttons use a dark green-gray border (`--line-strong` light value) so controls stay clearly visible on the light background.
- **Fixed hidden buttons**: a global `[hidden] { display: none !important }` rule — component `display` rules (`.button`) were overriding the `hidden` attribute, which made "Reprendre mon dossier" and "Déconnexion" visible at all times.
- **Form-first pages**: `dossier.html` opens directly on the case form and `agent.html` directly on the login form; the section headings moved inside the cards as a compact intro. "Courriel" renamed to **Email** (FR).
- **Arabic typography**: restored RTL letter-spacing/line-height overrides, reduced Arabic heading sizes and added `text-wrap: balance` so titles render as full sentences instead of one word per line.
- **Voice dictation errors**: `onerror` now distinguishes permission denied / service unreachable / no speech with dedicated messages in FR, AR, Darija (dictation still requires microphone permission and Chrome's speech service).
- Topbar: nav labels never wrap, theme toggle no longer gets squeezed, secure note stays on one line.
- **Microphone permission flow**: clicking 🎙 now explicitly requests microphone access first (this triggers the browser's native allow/deny prompt), then starts dictation. If the mic is blocked (denied, or suppressed by an embedded preview window), a helper panel appears under the question field explaining how to unblock it, with **Réessayer** (re-request permission) and **Ouvrir dans un nouvel onglet** (opens the page top-level, where the permission prompt is allowed) — translated in FR/AR/Darija.

## 1. Change summary

The single-page `index.html` has been split into a static multi-page site (no build step, same backend contract):

| Page | Content |
|---|---|
| `index.html` | Landing: project description, 3 service cards, "Pourquoi SAHLA" trust section, CTA band (**Créer un dossier** / **Espace agent**), FAQ. |
| `assistant.html` | Q&A assistant: language chooser (moved from the old landing), tips, ask form, answer panel. |
| `dossier.html` | Citizen flow: create/resume case, requirements checklist, document upload + analysis, verdict, QR, deadlines, signature. |
| `agent.html` | Officer space: login, case lookup + QR scan, requirements/documents review, missing-list, validate. |

New/changed features:

- **Light/dark theme toggle** (topbar, persisted in `localStorage["sahla-theme"]`, follows OS preference until first manual choice; `theme-color` meta kept in sync; applied pre-paint by an inline head script to avoid flashes).
- **Animated wave background** on every page: a fixed `<canvas>` rendering layered, slowly drifting teal glow-waves inspired by the supplied reference image; palette adapts to the active theme; static single frame under `prefers-reduced-motion`.
- **Navigation**: shared topbar with main nav (active page marked `aria-current`), mobile hamburger menu, footer nav, skip-to-content link.
- **Language persistence**: choice saved in `localStorage["sahla-lang"]` and restored (including `dir="rtl"`) before first paint on every page.
- **Light animations**: page fade-in, hero stagger, floating hero card, shimmer on the hero accent, scroll-reveal sections, hover lifts — all disabled under `prefers-reduced-motion`.
- **Honesty labels**: the "Échéances et rappels" and "Signature" cards now carry a `Service pas encore connecté` badge because `GET /deadlines` and `POST /cases/{code}/signature` are not in `API-OPENAPI.json`.
- **Code hardening for multi-page**: `workflows.js` now binds events through a guarded `on(id, …)` helper and guards every init path (`resumeCitizenCase`, `updateOfficerState`, signature canvas, kiosk reset), so both scripts run safely on all four pages; `app.js` guards all assistant-only bindings.
- All original visible text was kept. New strings (nav, trust section, CTA, FAQ, tips, theme labels, badge) are translated in **French, Arabic and Darija**.

Files: `index.html`, `assistant.html`, `dossier.html`, `agent.html`, `styles.css` (new design system), `workflows.css` (colors converted to theme tokens), `app.js` (extracted core + theme/waves/nav), `workflows.js` (guarded). `API-OPENAPI.json`, `README.md`, `README.txt` unchanged.

## 2. Endpoints used by each screen/action

All calls go to `meta[name=api-base-url]` → `http://localhost:8000/api/v1`.

**Every page**
- `GET /health` — service banner (demo/unavailable)
- `GET /procedures` — procedure catalogue (assistant + dossier selects, `sahla:procedures` event)

**assistant.html**
- `POST /assistant/ask` — ask a question
- `GET /procedures/{procedure_id}` — sources for cited requirements
- `POST /tts` — "Écouter" (falls back to browser `speechSynthesis`)

**dossier.html**
- `POST /cases` — create case (`X-Case-Token` returned, stored in `localStorage["sahla_case"]`)
- `GET /cases/{case_code}` — resume/refresh
- `POST /cases/{case_code}/documents` — upload pages (XHR with progress)
- `POST /cases/{case_code}/documents/{document_id}/analyze` — run analysis
- `GET /demo/documents`, `POST /cases/{case_code}/documents/demo` — demo documents
- `POST /cases/{case_code}/qr` — QR payload (only when backend verdict `can_issue_qr`)
- `DELETE /cases/{case_code}` — clear case
- `POST /tts` — read verdict aloud

**agent.html**
- `POST /auth/login` — officer session (`sessionStorage`, expiry-aware)
- `GET /officer/cases/{case_code}` — case view (QR scan fills the code client-side via `BarcodeDetector`, no endpoint)
- `POST /officer/cases/{case_code}/missing-list` — send missing list (preview required)
- `POST /officer/cases/{case_code}/validate` — validate case

Not used by the frontend although present in the contract: `POST /assistant/ask-audio`, `POST /assistant/ask-demo`, `GET /demo/questions`, `GET /audio/{audio_id}`.

## 3. Blocked / incomplete features (not hidden)

- **Deadlines** (`GET /deadlines`, `GET /deadlines/{id}/ics`) — no backend route in `API-OPENAPI.json`. UI kept but labeled *"Service pas encore connecté"*; clicking the button shows the API error.
- **Signature** (`POST /cases/{code}/signature`) — no backend route. Same labeling.
- **Live document analysis** — backend returns `demo_mode_live_unavailable` without a Gemini API key; demo documents remain the fallback.
- **Voice dictation** — browser Web Speech API only (Chromium); graceful message elsewhere.
- **QR camera scan** — requires `BarcodeDetector` (Chromium); manual code entry always available.
- Backend assumed running on `localhost:8000` with CORS allowing the frontend origin (unchanged from the original).

## 4. Manual test steps

1. **French**: open `/` → landing shows hero, services, trust, CTA, FAQ; topbar nav reaches all four pages; health banner reflects backend state.
2. **Arabic RTL**: topbar `ع` → whole UI flips to RTL (nav, forms, cards), titles change to Arabic; reload a subpage → still RTL (persisted).
3. **Darija**: `دار` → Darija strings; reload → persisted.
4. **Theme**: toggle 🌙/☀️ → full palette + wave colors change; reload → choice kept; OS dark mode respected before first choice.
5. **Mobile viewport (≤600 px)**: hamburger opens/closes the menu (also on Escape/outside click), buttons full width, cards stack.
6. **Citizen flow**: `Créer un dossier` → pick procedure, name → submit → workspace appears with code, checklist, upload area → add demo documents → verdict updates → QR button only when backend says eligible → "Effacer ce dossier" removes it.
7. **Officer flow**: `Espace agent` → login → lookup `SAH-XXXXXX` → requirements/documents columns → preview + send missing list → validate.
8. **Persistence**: create a case on `dossier.html`, visit `agent.html` and back → "Reprendre mon dossier" restores it (same origin).

## 5. Automated checks actually run

| Check | Result |
|---|---|
| `node --check app.js` / `node --check workflows.js` | pass |
| HTML well-formedness parse (4 pages) | pass |
| Duplicate `id` detection per page | pass |
| `aria-labelledby` / `aria-controls` / `label for` / `#anchor` targets exist | pass |
| Internal `.html` links resolve | pass |
| CSS brace/paren balance (`styles.css`, `workflows.css`) | pass |
| i18n coverage: 63 `data-i18n` keys in FR/AR/Darija, 56 `data-flow-i18n` keys in FR/AR; no key drift | pass |
| JS→HTML id cross-reference (every `$("#…")`/`on("…")` target exists) | pass |
| jsdom smoke suite (`smoke/smoke.js`): 69 checks — boots all 4 pages error-free, theme toggle + persistence, language → RTL + persistence, nav toggle, demo health banner, assistant Q&A round-trip, citizen case creation end-to-end, officer login + case lookup | **69/69 pass** |
