"""Pydantic models for the frozen assistant API contract."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AskTextRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=1000)
    language_hint: Literal["fr", "ar", "darija"] | None = None
    procedure_id: str | None = None
    want_audio: bool = True


class AskDemoRequest(BaseModel):
    demo_question_id: str


class AssistantAnswerSchema(BaseModel):
    transcript: str | None = None
    answer: str
    answer_language: Literal["fr", "ar", "darija"]
    procedure_id: str | None = None
    cited_requirement_ids: list[str] = Field(default_factory=list)
    out_of_scope: bool
    audio_url: str | None = None
    demo: bool


class AssistantModelResponse(BaseModel):
    answer: str
    answer_language: Literal["fr", "ar", "darija"]
    procedure_id: str | None = None
    cited_requirement_ids: list[str] = Field(default_factory=list)
    out_of_scope: bool


class VoiceModelResponse(AssistantModelResponse):
    transcript: str


class TtsRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    text: str = Field(min_length=1, max_length=1500)
    language: Literal["fr", "ar", "darija"]
