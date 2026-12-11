from sqlmodel import Field, SQLModel


class CaseRecord(SQLModel, table=True):
    case_code: str = Field(primary_key=True, index=True)
    procedure_id: str
    status: str = "draft"
    citizen_name_latin: str
    citizen_name_arabic: str | None = None
    language: str
    token_hash: str
    verdict_json: str | None = None
    missing_list_json: str | None = None
    has_signature: bool = False
    created_at: str
    expires_at: str
    demo: bool = False


class DocumentRecord(SQLModel, table=True):
    id: str = Field(primary_key=True)
    case_code: str = Field(foreign_key="caserecord.case_code", index=True)
    status: str = "uploaded"
    demo_document_id: str | None = None
    extraction_json: str | None = None
    error_json: str | None = None


class DocumentFileRecord(SQLModel, table=True):
    id: str = Field(primary_key=True)
    document_id: str = Field(foreign_key="documentrecord.id", index=True)
    filename: str
    content_type: str
    size_bytes: int
    pages: int | None = None
    storage_path: str
    position: int = 0


class ExtractionCacheRecord(SQLModel, table=True):
    content_hash: str = Field(primary_key=True, index=True)
    extraction_json: str
    source_case_code: str = Field(index=True)
    created_at: str
    expires_at: str = Field(index=True)


class OfficerRecord(SQLModel, table=True):
    id: str = Field(primary_key=True)
    email: str = Field(unique=True, index=True)
    password_hash: str
    name: str
    office: str
    created_at: str


class AuditLogRecord(SQLModel, table=True):
    id: str = Field(primary_key=True)
    officer_id: str = Field(index=True)
    case_code: str | None = Field(default=None, index=True)
    action: str
    created_at: str
