"""Load recorded AI outputs used by offline demo documents and questions."""

import json
import re

from app.config import DEMO_RESPONSES_DIR


def load_recorded_response(response_id: str) -> dict | None:
    """Return a recorded JSON response, rejecting unsafe IDs, linked, or invalid files."""
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", response_id):
        return None
    path = DEMO_RESPONSES_DIR / f"{response_id}.json"
    if path.is_symlink() or not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return None
    return payload if isinstance(payload, dict) else None
