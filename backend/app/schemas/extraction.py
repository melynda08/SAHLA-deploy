from typing import Literal

from pydantic import BaseModel, ConfigDict


class ExtractedFieldSchema(BaseModel):
    model_config = ConfigDict(extra="ignore")
    key: str
    value: str


class ExtractionSchema(BaseModel):
    """Raw OCR/AI output. ISO date fields are deliberately computed by backend code."""

    model_config = ConfigDict(extra="ignore")
    document_type: str
    readable: bool
    unreadable_reason: str | None = None
    name_on_document_raw: str | None = None
    issue_date_raw: str | None = None
    expiry_date_raw: str | None = None
    issuing_authority: str | None = None
    fields: list[ExtractedFieldSchema]
    handwritten: bool
    confidence: Literal["high", "medium", "low"]
