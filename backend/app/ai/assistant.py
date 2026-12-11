"""Citizen assistant: question (text or voice) -> AssistantAnswer grounded on the catalog.

The AI understands the question and writes the answer. The CODE then enforces the rules:
- cited requirement ids that are not in the catalog are removed;
- an unknown procedure id becomes null;
- no valid procedure and no valid citation -> out_of_scope;
- out_of_scope -> the fixed "ask at the counter" text from messages.py, never the model's text;
- question that does not say which procedure (several in the catalog) -> fixed "which one?" text
  plus the catalog titles, built by the code.
"""
from __future__ import annotations

import json
import re
from concurrent.futures import Future, ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from pathlib import Path
from typing import Literal

from google.genai import types
from pydantic import BaseModel, Field

from . import errors
from .catalog import compact_for_prompt, requirement_owner
from .gemini_client import TIMEOUT_AUDIO_S, TIMEOUT_TEXT_S, GeminiClient
from .messages import OUT_OF_SCOPE, WHICH_PROCEDURE

Language = Literal["fr", "ar", "darija"]
PROMPT_VERSION = "assistant_v1"
SYSTEM_PROMPT = (Path(__file__).parent / "prompts" / f"{PROMPT_VERSION}.md").read_text(encoding="utf-8")

MAX_QUESTION_CHARS = 1000
MAX_AUDIO_BYTES = 2 * 1024 * 1024
AUDIO_TYPES = {"audio/webm", "audio/ogg", "audio/mp4", "audio/mpeg", "audio/wav", "audio/x-wav", "audio/wave"}


class AssistantAnswer(BaseModel):
    """Same fields as the contract's AssistantAnswer."""
    transcript: str | None = None
    answer: str
    answer_language: Language
    procedure_id: str | None = None
    cited_requirement_ids: list[str] = Field(default_factory=list)
    out_of_scope: bool
    audio_url: str | None = None  # filled by the router with tts.synthesize() when want_audio
    demo: bool = False


class _ModelAnswer(BaseModel):
    """What we ask Gemini to return (structured output)."""
    answer: str
    answer_language: Language
    procedure_id: str | None = None
    cited_requirement_ids: list[str] = Field(default_factory=list)
    out_of_scope: bool
    asks_which_procedure: bool = False


class _ModelAudioAnswer(_ModelAnswer):
    transcript: str


def ask_text(
    question: str,
    catalog: list[dict],
    client: GeminiClient,
    *,
    language_hint: Language | None = None,
    procedure_id: str | None = None,
) -> AssistantAnswer:
    question = (question or "").strip()
    if not question or len(question) > MAX_QUESTION_CHARS:
        raise errors.validation_error("question must be 1-1000 characters")
    prompt = _build_prompt(catalog, language_hint, procedure_id) + f"\n\nQUESTION:\n<<<\n{question}\n>>>"
    raw = client.generate_json(
        contents=[prompt], output_model=_ModelAnswer, system=SYSTEM_PROMPT, timeout_s=TIMEOUT_TEXT_S
    )
    if language_hint is None and looks_like_darija(question) and raw.answer_language == "fr" and not raw.out_of_scope:
        # A Darija question answered in French (weaker backup models do it): ask once more, forcing Darija.
        raw = client.generate_json(
            contents=[_build_prompt(catalog, "darija", procedure_id) + f"\n\nQUESTION:\n<<<\n{question}\n>>>"],
            output_model=_ModelAnswer, system=SYSTEM_PROMPT, timeout_s=TIMEOUT_TEXT_S,
        )
    if raw.asks_which_procedure and procedure_id is None and (guess := guess_procedure(question, catalog)):
        # The question names exactly one procedure ("conditions pour devenir auto-entrepreneur") but the model
        # still asked "which procedure?": ask once more with that procedure as context.
        raw = client.generate_json(
            contents=[_build_prompt(catalog, language_hint, guess) + f"\n\nQUESTION:\n<<<\n{question}\n>>>"],
            output_model=_ModelAnswer, system=SYSTEM_PROMPT, timeout_s=TIMEOUT_TEXT_S,
        )
    if language_hint is None and raw.answer_language == "darija" and looks_like_msa(question):
        # A question in Modern Standard Arabic answered in Darija: answer in MSA.
        if raw.out_of_scope:
            raw = raw.model_copy(update={"answer_language": "ar"})
        else:
            retry = client.generate_json(
                contents=[_build_prompt(catalog, "ar", procedure_id) + f"\n\nQUESTION:\n<<<\n{question}\n>>>"],
                output_model=_ModelAnswer, system=SYSTEM_PROMPT, timeout_s=TIMEOUT_TEXT_S,
            )
            raw = retry.model_copy(update={"answer_language": "ar"}) if not retry.out_of_scope or raw.out_of_scope else raw
    known = requirement_owner(catalog)
    shown = raw.procedure_id in {p["id"] for p in catalog} or any(i in known for i in raw.cited_requirement_ids)
    if (raw.answer_language in ("ar", "darija") and shown and not raw.out_of_scope and not raw.asks_which_procedure
            and has_stray_latin(raw.answer)):
        # e.g. "(condition)" inside a Darija answer: ask once more, insisting on Arabic script only.
        retry = client.generate_json(
            contents=[_build_prompt(catalog, raw.answer_language, procedure_id)
                      + "\nWrite the answer in Arabic script only, copying catalog labels exactly."
                      + f"\n\nQUESTION:\n<<<\n{question}\n>>>"],
            output_model=_ModelAnswer, system=SYSTEM_PROMPT, timeout_s=TIMEOUT_TEXT_S,
        )
        if not has_stray_latin(retry.answer):
            raw = retry
        else:  # still mixed languages: show the official labels instead
            raw = raw.model_copy(update={"answer": ""})
    if (raw.answer_language == "fr" and shown and not raw.out_of_scope and not raw.asks_which_procedure
            and _ARABIC.search(raw.answer)):
        # Darija labels inside a French answer (weaker backup models do it): ask once more, French only.
        retry = client.generate_json(
            contents=[_build_prompt(catalog, "fr", procedure_id)
                      + "\nWrite the answer in French only, copying the catalog's French (fr) labels exactly."
                      + f"\n\nQUESTION:\n<<<\n{question}\n>>>"],
            output_model=_ModelAnswer, system=SYSTEM_PROMPT, timeout_s=TIMEOUT_TEXT_S,
        )
        if not _ARABIC.search(retry.answer):
            raw = retry
    if language_hint is None and raw.answer_language in ("ar", "fr") and looks_like_darija(question):
        raw = raw.model_copy(update={"answer_language": "darija"} if raw.answer_language == "ar" or raw.out_of_scope else {})
    return finalize(raw, catalog, fallback_language=language_hint)


def ask_audio(
    audio: bytes,
    mime_type: str,
    catalog: list[dict],
    client: GeminiClient,
    *,
    language_hint: Language | None = None,
    procedure_id: str | None = None,
) -> AssistantAnswer:
    """One Gemini call returns the transcript and the answer (BACKEND.md §4).
    If every Gemini model fails and a backup (Groq) is configured: Whisper transcript, then the text path."""
    mime = (mime_type or "").split(";")[0].strip().lower()
    if mime not in AUDIO_TYPES:
        raise errors.validation_error(f"unsupported audio type {mime_type!r}")
    if not audio:
        raise errors.validation_error("empty audio")
    if len(audio) > MAX_AUDIO_BYTES:
        raise errors.file_too_large("audio over 2 MB")
    prompt = (
        _build_prompt(catalog, language_hint, procedure_id)
        + "\n\nQUESTION: in the attached audio recording."
        + "\nFirst write `transcript`: exactly what the citizen said (Darija in Arabic script), then answer it."
    )
    backup = getattr(client, "backup", None)
    if backup and getattr(client, "text_first", "gemini") == "groq":
        # Gemini only writes down what was said (its strength in Darija); the answer goes through the same
        # path as a typed question, so voice and text answers have the same quality and guardrails.
        # Gemini and Whisper start together: Gemini's transcript is better in Darija, but if it is not back within
        # GEMINI_TRANSCRIPT_WAIT_S, Whisper's (usually ready in ~1 s) is used, so a slow Gemini never makes us wait.
        def gemini_transcript() -> str:
            return client.generate_json(
                contents=[TRANSCRIBE_PROMPT, types.Part.from_bytes(data=audio, mime_type=mime)],
                output_model=_Transcript, system=TRANSCRIBE_SYSTEM, timeout_s=TIMEOUT_AUDIO_S, temperature=0.0,
            ).transcript.strip()

        gemini = None if client.gemini_down() else _POOL.submit(gemini_transcript)
        whisper = _POOL.submit(backup.transcribe, audio, mime, timeout_s=TIMEOUT_AUDIO_S)
        transcript = _first_transcript(gemini, whisper)
        return _answer_transcript(transcript, catalog, client, language_hint, procedure_id)
    if not (backup and client.gemini_down()):
        try:
            raw = client.generate_json(
                contents=[prompt, types.Part.from_bytes(data=audio, mime_type=mime)],
                output_model=_ModelAudioAnswer,
                system=SYSTEM_PROMPT,
                timeout_s=TIMEOUT_AUDIO_S,
            )
            return finalize(raw, catalog, transcript=raw.transcript.strip() or None, fallback_language=language_hint)
        except errors.AiModuleError as exc:
            if not (backup and exc.retryable):
                raise
    # Gemini is down: transcribe with the backup's Whisper, then answer the text (goes to the backup too).
    return _answer_transcript(backup.transcribe(audio, mime, timeout_s=TIMEOUT_AUDIO_S), catalog, client,
                              language_hint, procedure_id)


GEMINI_TRANSCRIPT_WAIT_S = 4
_POOL = ThreadPoolExecutor(max_workers=8, thread_name_prefix="sahla-stt")


def _first_transcript(gemini: Future | None, whisper: Future) -> str:
    """Gemini's transcript if it comes within GEMINI_TRANSCRIPT_WAIT_S, else Whisper's, else Gemini's late one."""
    if gemini is not None:
        try:
            text = gemini.result(timeout=GEMINI_TRANSCRIPT_WAIT_S)
            if text:
                return text
        except (FutureTimeout, errors.AiModuleError):
            pass
    try:
        return whisper.result()
    except errors.AiModuleError:
        if gemini is None:
            raise
        return gemini.result()  # Whisper failed: wait for Gemini after all (raises if it failed too)


TRANSCRIBE_SYSTEM = "You transcribe short questions spoken by Algerian citizens at an administration counter."
TRANSCRIBE_PROMPT = (
    "Write exactly what is said in the attached recording, word for word, in the language spoken. "
    "Algerian Darija goes in Arabic script; French words stay as spoken. Do not answer, do not translate, do not add anything."
)


class _Transcript(BaseModel):
    transcript: str


def _answer_transcript(transcript: str, catalog, client, language_hint, procedure_id) -> AssistantAnswer:
    transcript = (transcript or "").strip()
    if not transcript:
        raise errors.ai_invalid_response("empty transcript")
    if language_hint is None and re.search(r"[\u0600-\u06FF]", transcript):
        language_hint = "darija"  # spoken Arabic at an Algerian counter: answer in Darija
    answer = ask_text(transcript[:MAX_QUESTION_CHARS], catalog, client, language_hint=language_hint, procedure_id=procedure_id)
    return answer.model_copy(update={"transcript": transcript})


_ARABIC = re.compile(r"[\u0600-\u06FF]")
_MOROCCAN_WORDS = [  # (Moroccan word, Algerian word) for Darija answers
    (r"(?<!\w)(?:يخصك|خاصك|خصك)(?!\w)", "لازمك"),
    (r"(?<!\w)دابا(?!\w)", "دروك"),
    (r"(?<!\w)شنو(?!\w)", "واش"),
]
_INTERNAL_ID = re.compile(r"[ \t]*[(\[]?\breq-[a-z0-9-]+\b[)\]]?", re.IGNORECASE)
TO_VERIFY_MARK = {"fr": "(à vérifier)", "ar": "(قيد التحقق)", "darija": "(مازال ما تأكدناش)"}
_DARIJA_LATIN = re.compile(
    r"\b(wach|wesh|wash|kifach|kifah|chhal|ch7al|lazem\w*|bach|rani|raki|3and\w*|ndir|nqder|bghit|win|ta3\w*|bezaf|mazal)\b"
    r"|[a-z][379][a-z]|[379][a-z]{2}", re.IGNORECASE)


_DARIJA_ARABIC = re.compile(r"(^|\s)(كيفاش|واش|وين|شحال|قداش|باش|لازمني|لازمك|نقدر|بغيت|راني|راك|تاعي|ديالي|ماشي|بصح|دروك)(\s|$|[؟?،,.])")


_ALLOWED_LATIN = {"anae", "casnos", "dgi", "dge", "cdi", "cpi", "cnas", "g", "n", "nif", "rc"}


def has_stray_latin(answer: str) -> bool:
    """English / French words inside an Arabic-script answer (agency names and form codes allowed)."""
    answer = _INTERNAL_ID.sub("", answer)  # internal ids are removed later anyway
    return any(w.casefold() not in _ALLOWED_LATIN for w in re.findall(r"[A-Za-zÀ-ÿ]{2,}", answer))


_MSA_ARABIC = re.compile(r"(^|\s)(ما هي|ماهي|ما هو|ماهو|كيف|هل|أريد|اريد|المطلوبة|يجب|لماذا|متى|أين)(\s|$|[؟?،,.])")
# Words that name one procedure without doubt (only used when the model asks "which procedure?").
_PROCEDURE_KEYWORDS = {
    "anae-registration": ("anae", "auto-entrepreneur", "auto entrepreneur", "autoentrepreneur", "مقاول ذاتي",
                          "المقاول الذاتي", "أوطو أونتروبرونور", "اوطو انتروبرونور"),
    "casnos-affiliation": ("casnos", "كاسنوس"),
    "dgi-fiscal-file": ("dgi", "fiscal", "جبائي"),
}


def _too_thin(answer: str, title: str | None, lang: str) -> bool:
    """Fewer than 10 letters once the title and the "to verify" marks are removed ("لازمك" alone)."""
    body = answer.replace(title or "\0", "")
    for mark in TO_VERIFY_MARK.values():
        body = body.replace(mark, "")
    return len(re.findall(r"[^\W\d_]", body)) < 10


def official_list(proc: str, cited: list[str], catalog: list[dict], lang: str) -> str:
    """Title + the cited requirements (all of them if none cited), labels copied from the catalog."""
    p = next(p for p in catalog if p["id"] == proc)
    reqs = [r for r in p.get("requirements", []) if not cited or r["id"] in cited]
    lines = [f"{p['title'].get(lang) or p['title']['ar']}{' :' if lang == 'fr' else ':'}"]
    for r in reqs:
        label = r["label"].get(lang) or r["label"].get("ar") or r["label"]["fr"]
        lines.append(f"- {label}" + (f" {TO_VERIFY_MARK[lang]}" if r.get("status") != "verified" else ""))
    return "\n".join(lines)


def looks_like_msa(question: str) -> bool:
    """Modern Standard Arabic ("ما هي الوثائق المطلوبة"), not Darija."""
    return bool(_MSA_ARABIC.search(question)) and not looks_like_darija(question)


def guess_procedure(question: str, catalog: list[dict]) -> str | None:
    """The one catalog procedure the question names, or None (none or several)."""
    q = question.casefold()
    ids = {p["id"] for p in catalog}
    hits = [pid for pid, words in _PROCEDURE_KEYWORDS.items() if pid in ids and any(w in q for w in words)]
    return hits[0] if len(hits) == 1 else None


def looks_like_darija(question: str) -> bool:
    """Darija in Latin letters ("wach lazem", "3andi") or in Arabic letters ("كيفاش", "واش", "باش")."""
    return looks_like_latin_darija(question) or bool(_DARIJA_ARABIC.search(question))


def looks_like_latin_darija(question: str) -> bool:
    """Darija typed in Latin letters ("wach lazem", "3andi", "ch7al"): no Arabic letters and Darija markers."""
    return not re.search(r"[\u0600-\u06FF]", question) and bool(_DARIJA_LATIN.search(question))


def finalize(
    raw: _ModelAnswer,
    catalog: list[dict],
    *,
    transcript: str | None = None,
    fallback_language: Language | None = None,
) -> AssistantAnswer:
    """Code-side guardrails. Pure function, unit-tested."""
    owner = requirement_owner(catalog)
    procedure_ids = {p["id"] for p in catalog}

    proc = raw.procedure_id if raw.procedure_id in procedure_ids else None
    cited = list(dict.fromkeys(i for i in raw.cited_requirement_ids if i in owner))  # known ids, deduped
    if proc is None and cited:
        proc = owner[cited[0]]
    cited = [i for i in cited if owner[i] == proc]  # only ids of the procedure we answer about

    lang: Language = raw.answer_language or fallback_language or "darija"
    if raw.asks_which_procedure and not raw.out_of_scope and not cited and len(catalog) > 1:
        titles = "\n".join(f"- {p['title'].get(lang) or p['title']['ar']}" for p in catalog)
        return AssistantAnswer(
            transcript=transcript, answer=f"{WHICH_PROCEDURE[lang]}\n{titles}", answer_language=lang,
            procedure_id=None, cited_requirement_ids=[], out_of_scope=False,
        )
    answer = (raw.answer or "").replace("\\n", "\n").strip()  # some models write a literal "\n"
    answer = _INTERNAL_ID.sub("", answer)  # never show internal ids ("(req-dgi-g8)") to the citizen
    for p in catalog:  # a procedure id in the text ("dgi-fiscal-file :") becomes its official title
        if p["id"] in answer:
            answer = answer.replace(p["id"], p["title"].get(lang) or p["title"]["ar"])
    answer = re.sub(r"[ \t]+\n", "\n", answer).strip()
    if lang == "darija":  # Algerian words, never Moroccan ones
        for pattern, algerian in _MOROCCAN_WORDS:
            answer = re.sub(pattern, algerian, answer)
    if lang == "ar":  # Modern Standard Arabic: no Darija words
        answer = re.sub(r"(?<!\w)لازمك(?!\w)", "يلزمك", answer)
    title = proc and (next(p for p in catalog if p["id"] == proc)["title"].get(lang))
    if title:  # heading on its own line: "title:\nfirst item"
        m = re.match(re.escape(title) + r"[ \t]*:[ \t]*(?=\S)", answer)
        if m:
            answer = f"{title}{' :' if lang == 'fr' else ':'}\n{answer[m.end():]}"
    statuses = {r["id"]: r.get("status") for p in catalog for r in p.get("requirements", [])}
    if cited and all(statuses.get(i) == "verified" for i in cited):  # a verified item is never "to verify"
        for mark in TO_VERIFY_MARK.values():
            answer = answer.replace(" " + mark, "").replace(mark, "")
    for other_lang, mark in TO_VERIFY_MARK.items():  # the "to verify" mark always in the answer's language
        if other_lang != lang:
            answer = answer.replace(mark, TO_VERIFY_MARK[lang])
    if any(statuses.get(i) == "to_verify" for i in cited) and TO_VERIFY_MARK[lang] not in answer:
        answer = f"{answer} {TO_VERIFY_MARK[lang]}"  # an unverified item is always shown as "to verify"
    if proc and not raw.out_of_scope and _too_thin(answer, title, lang):
        # Empty, cut or unusable answer (weaker backup models): the official list straight from the data.
        answer = official_list(proc, cited, catalog, lang)
    out_of_scope = raw.out_of_scope or proc is None or not answer
    if out_of_scope:
        return AssistantAnswer(
            transcript=transcript, answer=OUT_OF_SCOPE[lang], answer_language=lang,
            procedure_id=None, cited_requirement_ids=[], out_of_scope=True,
        )
    return AssistantAnswer(
        transcript=transcript, answer=answer, answer_language=lang,
        procedure_id=proc, cited_requirement_ids=cited, out_of_scope=False,
    )


def _build_prompt(catalog: list[dict], language_hint: str | None, procedure_id: str | None) -> str:
    parts = ["CATALOG:", json.dumps(compact_for_prompt(catalog), ensure_ascii=False, separators=(",", ":"))]
    if procedure_id:
        parts.append(f"\nCONTEXT: the citizen is currently looking at procedure '{procedure_id}'.")
    if language_hint:
        parts.append(f"\nFORCED LANGUAGE: answer in {language_hint}.")
    return "\n".join(parts)


# ---- demo mode: recorded answers -----------------------------------------------
def normalize_question(q: str) -> str:
    q = re.sub(r"[^\w\s]", " ", q.casefold())
    return re.sub(r"\s+", " ", q).strip()


def recorded_answer(question: str, demo_dir: Path) -> AssistantAnswer:
    """In demo mode, return the answer recorded by scripts/ai_record_demo.py for this question,
    or demo_mode_live_unavailable (409) if the question was not recorded."""
    path = demo_dir / "responses" / "assistant.json"
    try:
        recorded = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        recorded = {}
    entry = recorded.get(normalize_question(question))
    if not entry:
        raise errors.demo_unavailable("question not recorded")
    return AssistantAnswer(**{**entry["answer"], "demo": True})
