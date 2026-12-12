"""Officer note translation fr -> ar, darija (BACKEND.md §4).

Numbers and document names must survive the translation. This is checked in code:
if a translation drops or changes one, that language gets the original French text instead.
"""
from __future__ import annotations

import json
import logging
import re
from collections import Counter
from pathlib import Path

from pydantic import BaseModel

from .errors import AiModuleError
from .gemini_client import TIMEOUT_TEXT_S, GeminiClient

log = logging.getLogger("sahla.ai")
SYSTEM_PROMPT = (Path(__file__).parent / "prompts" / "translate_v1.md").read_text(encoding="utf-8")
_ARTICLE = re.compile(r"^(?:وال|بال|فال|كال|لل|ال)")  # article, with و/ب/ف/ك/ل glued in front
_ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


class _ModelTranslation(BaseModel):
    ar: str
    darija: str


def translate_note(note_fr: str, client: GeminiClient | None, *, glossary: list[dict] = ()) -> dict:
    """Returns a LocalizedText {fr, ar, darija}. Never raises for AI problems: falls back to French.

    glossary: requirement labels (LocalizedText) of the procedure, so document names stay exact.
    """
    note_fr = (note_fr or "").strip()
    if not note_fr:
        raise ValueError("empty note")
    if client is None:
        return {"fr": note_fr, "ar": note_fr, "darija": note_fr}

    note_key = _latin_key(note_fr)
    used = [g for g in glossary if g.get("fr") and _latin_key(g["fr"]) in note_key]
    prompt = (
        "GLOSSARY:\n"
        + json.dumps([{"fr": g["fr"], "ar": g["ar"], "darija": g.get("darija") or g["ar"]} for g in used], ensure_ascii=False)
        + f"\n\nNOTE:\n<<<\n{note_fr}\n>>>"
    )
    try:
        out = client.generate_json(
            contents=[prompt], output_model=_ModelTranslation, system=SYSTEM_PROMPT,
            timeout_s=TIMEOUT_TEXT_S, temperature=0.0,
        )
    except AiModuleError as exc:
        log.warning("translation failed, keeping French: %s", exc)
        return {"fr": note_fr, "ar": note_fr, "darija": note_fr}

    result = {"fr": note_fr}
    for lang in ("ar", "darija"):
        text = re.sub(r"(^|\s)لل\s+(?=[\u0621-\u064A])", r"\1لل", getattr(out, lang).strip())  # "لل شباك" -> "للشباك"
        names = [g.get(lang) or g["ar"] for g in used]
        result[lang] = text if text and keeps_facts(note_fr, text, names) else note_fr
    return result


def _latin_key(text: str) -> str:
    """French text for matching: lower case, ’ -> ', dashes and punctuation ignored, spaces collapsed, and a
    parenthesis note dropped ("Carte (facultative)" matches "carte")."""
    text = re.sub(r"\([^)]*\)", " ", text.casefold().replace("’", "'"))
    return " ".join(re.findall(r"[\w']+", text))


def digits(text: str) -> Counter:
    return Counter(re.findall(r"\d+", text.translate(_ARABIC_DIGITS)))


def _loose(text: str) -> str:
    """Arabic text without the article ال, hamza/ta-marbuta variants, tashkeel and punctuation,
    so "الوثيقة الوهمية أ" still matches the glossary name "وثيقة وهمية أ"."""
    text = re.sub(r"[\u064B-\u0652\u0640]", "", text)  # tashkeel, tatweel
    text = text.translate(str.maketrans("أإآة", "اااه"))
    words = re.findall(r"\w+", text.casefold())
    return " ".join(_ARTICLE.sub("", w) if len(w) > 3 else w for w in words)


def keeps_facts(source_fr: str, translation: str, required_names: list[str]) -> bool:
    """Same numbers (as a multiset) and every glossary name present (article ال and glued و/ب/ل ignored)."""
    if digits(source_fr) != digits(translation):
        return False
    loose = _loose(translation)
    return all(_name_pattern(name).search(loose) for name in required_names)


def _name_pattern(name: str) -> re.Pattern:
    """The name as whole words; its first word may carry a glued و/ب/ل/ف/ك ("ووثيقة", "بشهادة")."""
    words = [re.escape(w) for w in _loose(name).split()]
    return re.compile(r"(?<!\w)[وبلفك]?" + r"\s+".join(words) + r"(?!\w)")
