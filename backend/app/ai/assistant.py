"""Catalog-grounded citizen assistant. The model never receives external legal sources."""

import json

from app.ai.gemini_client import generate_json
from app.api.procedures import load_procedure
from app.config import BACKEND_DIR, PROCEDURES_DIR
from app.schemas.assistant import AssistantModelResponse, VoiceModelResponse


async def answer_text(
    *, question: str, language: str | None, procedure_id: str | None
) -> dict:
    catalog = _catalog(procedure_id)
    prompt = _assistant_prompt(question, language, catalog)
    response = await generate_json(
        prompt=prompt,
        parts=[],
        response_model=AssistantModelResponse,
        timeout_seconds=20,
    )
    return _sanitize_answer(response.model_dump(mode="json"), catalog, language)


async def answer_audio(
    *,
    audio_bytes: bytes,
    mime_type: str,
    language: str | None,
    procedure_id: str | None,
) -> dict:
    from google.genai import types

    catalog = _catalog(procedure_id)
    template = (
        BACKEND_DIR / "app" / "ai" / "prompts" / "assistant_voice_v1.txt"
    ).read_text(encoding="utf-8")
    language_instruction = (
        language
        or "the same language as the spoken question (French, Arabic, or Algerian Darija)"
    )
    prompt = template.replace("{language}", language_instruction).replace(
        "{catalog}", json.dumps(catalog, ensure_ascii=False)
    )
    response = await generate_json(
        prompt=prompt,
        parts=[types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)],
        response_model=VoiceModelResponse,
        timeout_seconds=30,
    )
    answer = _sanitize_answer(response.model_dump(mode="json"), catalog, language)
    answer["transcript"] = response.transcript
    return answer


def _catalog(procedure_id: str | None) -> list[dict]:
    if not PROCEDURES_DIR.is_dir():
        return []
    if procedure_id:
        procedure = load_procedure(procedure_id)
        return [procedure] if procedure is not None else []
    catalog = []
    for path in sorted(PROCEDURES_DIR.glob("*.json")):
        procedure = load_procedure(path.stem)
        if procedure is not None:
            catalog.append(procedure)
    return catalog


def _assistant_prompt(question: str, language: str | None, catalog: list[dict]) -> str:
    template = (BACKEND_DIR / "app" / "ai" / "prompts" / "assistant_v1.txt").read_text(
        encoding="utf-8"
    )
    language_instruction = (
        language
        or "the same language as the citizen's question (French, Arabic, or Algerian Darija)"
    )
    return (
        template.replace("{language}", language_instruction)
        .replace("{catalog}", json.dumps(catalog, ensure_ascii=False))
        .replace("{question}", question)
    )


def _sanitize_answer(payload: dict, catalog: list[dict], language: str | None) -> dict:
    valid_ids = {
        str(requirement.get("id"))
        for procedure in catalog
        for requirement in procedure.get("requirements", [])
    }
    citations = [
        item for item in payload.get("cited_requirement_ids", []) if item in valid_ids
    ]
    procedure_ids = {item.get("id") for item in catalog}
    procedure_id = payload.get("procedure_id")
    if procedure_id not in procedure_ids:
        procedure_id = None
    out_of_scope = bool(payload.get("out_of_scope")) or not catalog
    answer_language = (
        language
        if language in {"fr", "ar", "darija"}
        else payload.get("answer_language")
    )
    if answer_language not in {"fr", "ar", "darija"}:
        answer_language = "darija"
    answer = payload.get("answer") or "يرجى التأكد من المعلومات لدى الشباك المختص."
    if not catalog:
        fallback_answers = {
            "fr": "Nous ne disposons pas d’informations fiables sur cette démarche. Veuillez vérifier auprès du guichet compétent.",
            "ar": "لا تتوفر لدينا معلومات موثوقة حول هذا الإجراء. يرجى التأكد لدى الشباك المختص.",
            "darija": "ما عندناش معلومات موثوقة على هاذ الإجراء. تأكد من الشباك المختص.",
        }
        answer = fallback_answers[answer_language]
        citations = []
    elif out_of_scope:
        citations = []
    return {
        "transcript": payload.get("transcript"),
        "answer": answer,
        "answer_language": answer_language,
        "procedure_id": procedure_id,
        "cited_requirement_ids": citations,
        "out_of_scope": out_of_scope,
        "audio_url": None,
        "demo": False,
    }
