"""Pydantic models matching the frozen procedures section of the API contract."""

from datetime import date, datetime
from typing import Literal

from pydantic import AnyUrl, BaseModel, ConfigDict, Field, model_validator


class LocalizedTextSchema(BaseModel):
    model_config = ConfigDict(extra="ignore")
    fr: str
    ar: str
    darija: str | None = None


class SourceSchema(BaseModel):
    model_config = ConfigDict(extra="ignore")
    title: str
    url: AnyUrl | None = None
    reference: str | None = None
    consulted_on: date


class RequirementSchema(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    document_type: str
    label: LocalizedTextSchema
    required: bool
    max_age_days: int | None = Field(default=None, ge=0)
    must_not_be_expired: bool
    required_fields: list[str]
    notes: LocalizedTextSchema | None = None
    source: SourceSchema | None = None
    status: Literal["verified", "to_verify"]
    verified_by: str | None = None

    @model_validator(mode="after")
    def do_not_claim_unverified_sources(self):
        if self.status == "verified" and (
            self.source is None
            or not (self.source.url or self.source.reference)
            or not self.verified_by
        ):
            self.status = "to_verify"
        return self


class ProcedureSchema(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    agency: Literal["ANAE", "DGI", "CASNOS", "other"]
    title: LocalizedTextSchema
    summary: LocalizedTextSchema
    requirements: list[RequirementSchema]
    bring_in_person: list[LocalizedTextSchema] = Field(default_factory=list)
    data_status: Literal["verified", "to_verify"]
    updated_at: datetime

    @model_validator(mode="after")
    def mark_procedure_unverified_if_any_requirement_is(self):
        requirement_ids = [item.id for item in self.requirements]
        if len(requirement_ids) != len(set(requirement_ids)):
            raise ValueError("Procedure requirement IDs must be unique")
        if any(item.status == "to_verify" for item in self.requirements):
            self.data_status = "to_verify"
        return self
