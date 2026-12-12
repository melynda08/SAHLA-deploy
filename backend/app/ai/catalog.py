"""Procedures catalog helpers. The catalog is the list of Procedure objects from
backend/data/procedures/*.json (contract schema `Procedure`). It is the ONLY knowledge the assistant uses.
"""
from __future__ import annotations

import json
from pathlib import Path


def load_catalog(directory: str | Path) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(directory).glob("*.json"))]


def compact_for_prompt(catalog: list[dict]) -> list[dict]:
    """Only what the model needs, as small as possible (Groq free plan: 8,000 tokens/minute per model).

    Names the answer quotes (titles, requirement labels) keep fr / ar / darija; explanations (summary, notes)
    keep French only, the model translates their meaning. Empty / default fields are dropped.
    """
    out = []
    for proc in catalog:
        item = {
            "id": proc["id"],
            "agency": proc.get("agency"),
            "title": _names(proc.get("title")),
            "summary_fr": (proc.get("summary") or {}).get("fr"),
            "requirements": [_requirement(r) for r in proc.get("requirements", [])],
        }
        if proc.get("bring_in_person"):
            item["bring_in_person"] = [_names(x) for x in proc["bring_in_person"]]
        out.append(item)
    return out


def _names(text: dict | None) -> dict | None:
    """LocalizedText without empty values (darija null -> the model uses ar, as the prompt says)."""
    return {k: v for k, v in (text or {}).items() if v} or None


def _requirement(r: dict) -> dict:
    item = {"id": r["id"], "label": _names(r.get("label")), "required": r.get("required"), "status": r.get("status")}
    if r.get("max_age_days"):
        item["max_age_days"] = r["max_age_days"]
    if r.get("must_not_be_expired"):
        item["must_not_be_expired"] = True
    if (r.get("notes") or {}).get("fr"):
        item["notes_fr"] = r["notes"]["fr"]
    return item


def requirement_owner(catalog: list[dict]) -> dict[str, str]:
    """requirement id -> procedure id"""
    return {r["id"]: p["id"] for p in catalog for r in p.get("requirements", [])}


def all_labels(catalog: list[dict]) -> list[dict]:
    """Every requirement label (LocalizedText), used as a glossary for translation checks."""
    return [r["label"] for p in catalog for r in p.get("requirements", []) if r.get("label")]
