"""Procedures catalog helpers. The catalog is the list of Procedure objects from
backend/data/procedures/*.json (contract schema `Procedure`). It is the ONLY knowledge the assistant uses.
"""
from __future__ import annotations

import json
from pathlib import Path


def load_catalog(directory: str | Path) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(directory).glob("*.json"))]


def compact_for_prompt(catalog: list[dict]) -> list[dict]:
    """Only what the model needs to answer, to keep the prompt small and focused."""
    out = []
    for proc in catalog:
        out.append({
            "id": proc["id"],
            "agency": proc.get("agency"),
            "title": proc.get("title"),
            "summary": proc.get("summary"),
            "data_status": proc.get("data_status"),
            "requirements": [
                {
                    "id": r["id"],
                    "label": r.get("label"),
                    "required": r.get("required"),
                    "must_not_be_expired": r.get("must_not_be_expired"),
                    "max_age_days": r.get("max_age_days"),
                    "notes": r.get("notes"),
                    "status": r.get("status"),
                }
                for r in proc.get("requirements", [])
            ],
            "bring_in_person": proc.get("bring_in_person", []),
        })
    return out


def requirement_owner(catalog: list[dict]) -> dict[str, str]:
    """requirement id -> procedure id"""
    return {r["id"]: p["id"] for p in catalog for r in p.get("requirements", [])}


def all_labels(catalog: list[dict]) -> list[dict]:
    """Every requirement label (LocalizedText), used as a glossary for translation checks."""
    return [r["label"] for p in catalog for r in p.get("requirements", []) if r.get("label")]
