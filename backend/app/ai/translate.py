"""Translate officer notes while preserving dates, numbers and document labels."""

import re

from pydantic import BaseModel

from app.ai.gemini_client import generate_json
from app.config import BACKEND_DIR


class TranslationResponse(BaseModel):
    ar: str
    darija: str


def _protected_tokens(value: str) -> set[str]:
    return set(re.findall(r"\d+(?:[./-]\d+)*", value))


async def translate_officer_note(
    text: str, requirement_labels: list[str]
) -> dict[str, str | None]:
    template = (
        BACKEND_DIR / "app" / "ai" / "prompts" / "translate_officer_note_v1.txt"
    ).read_text(encoding="utf-8")
    prompt = template.replace("{labels}", repr(requirement_labels)).replace(
        "{note}", text
    )
    result = await generate_json(
        prompt=prompt,
        parts=[],
        response_model=TranslationResponse,
        timeout_seconds=20,
    )
    expected = _protected_tokens(text)
    if expected != _protected_tokens(result.ar) or expected != _protected_tokens(
        result.darija
    ):
        return {"fr": text, "ar": "", "darija": None}
    labels_to_preserve = [
        label
        for label in requirement_labels
        if label and label.casefold() in text.casefold()
    ]
    if any(
        label.casefold() not in result.ar.casefold()
        or label.casefold() not in result.darija.casefold()
        for label in labels_to_preserve
    ):
        return {"fr": text, "ar": "", "darija": None}
    return {"fr": text, "ar": result.ar, "darija": result.darija}
