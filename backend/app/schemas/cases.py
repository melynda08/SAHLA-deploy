from typing import Literal

from pydantic import BaseModel, Field


class CreateCaseRequest(BaseModel):
    procedure_id: str
    citizen_name_latin: str = Field(min_length=2, max_length=120)
    citizen_name_arabic: str | None = Field(default=None, max_length=120)
    language: Literal["fr", "ar", "darija"]


class DemoDocumentRequest(BaseModel):
    demo_document_id: str


class LoginRequest(BaseModel):
    email: str
    password: str


class MissingListItemRequest(BaseModel):
    requirement_id: str | None = None
    free_text_fr: str | None = Field(default=None, max_length=300)


class MissingListRequest(BaseModel):
    items: list[MissingListItemRequest] = Field(min_length=1)
    note_fr: str | None = Field(default=None, max_length=1000)
