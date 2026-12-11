from pathlib import Path
from typing import Any, Protocol


class ExtractionProvider(Protocol):
    """Integration boundary for P3/P2 document extraction; never calls Gemini here."""

    async def extract_document(self, *, files: list[Path], procedure: dict[str, Any]) -> dict[str, Any]:
        """Return raw Extraction fields exactly as read from the document."""
        ...
