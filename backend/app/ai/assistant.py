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
    """One Gemini call returns the transcript and the answer (BACKEND.md §4)."""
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
    raw = client.generate_json(
        contents=[prompt, types.Part.from_bytes(data=audio, mime_type=mime)],
        output_model=_ModelAudioAnswer,
        system=SYSTEM_PROMPT,
        timeout_s=TIMEOUT_AUDIO_S,
    )
    return finalize(raw, catalog, transcript=raw.transcript.strip() or None, fallback_language=language_hint)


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
    parts = ["CATALOG:", json.dumps(compact_for_prompt(catalog), ensure_ascii=False)]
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
