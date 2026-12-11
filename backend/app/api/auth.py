"""Seeded officer authentication using bcrypt password hashes and short-lived JWTs."""

import uuid
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Header, HTTPException
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlmodel import Session, select

from app.config import JWT_ALGORITHM, JWT_SECRET, OFFICER_TOKEN_TTL_SECONDS
from app.database import get_session
from app.models.records import AuditLogRecord, OfficerRecord
from app.schemas.cases import LoginRequest

router = APIRouter(prefix="/auth", tags=["officer"])
password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return password_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_context.verify(password, password_hash)
    except (ValueError, TypeError):
        return False


def create_access_token(officer: OfficerRecord) -> str:
    expires_at = datetime.now(UTC) + timedelta(seconds=OFFICER_TOKEN_TTL_SECONDS)
    return jwt.encode(
        {"sub": officer.id, "exp": expires_at},
        JWT_SECRET,
        algorithm=JWT_ALGORITHM,
    )


def get_current_officer(
    authorization: str | None = Header(default=None, alias="Authorization"),
    session: Session = Depends(get_session),
) -> OfficerRecord:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401)
    token = authorization[7:].strip()
    if not token:
        raise HTTPException(status_code=401)
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        officer_id = payload.get("sub")
    except JWTError as exc:
        raise HTTPException(status_code=401) from exc
    officer = session.get(OfficerRecord, officer_id) if officer_id else None
    if officer is None:
        raise HTTPException(status_code=401)
    return officer


@router.post("/login")
def officer_login(payload: LoginRequest, session: Session = Depends(get_session)):
    email = payload.email.strip().casefold()
    officer = session.exec(
        select(OfficerRecord).where(OfficerRecord.email == email)
    ).first()
    if officer is None or not verify_password(payload.password, officer.password_hash):
        raise HTTPException(status_code=401)

    session.add(
        AuditLogRecord(
            id=uuid.uuid4().hex,
            officer_id=officer.id,
            case_code=None,
            action="login",
            created_at=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        )
    )
    session.commit()
    return {
        "access_token": create_access_token(officer),
        "expires_in": OFFICER_TOKEN_TTL_SECONDS,
        "officer": {"id": officer.id, "name": officer.name, "office": officer.office},
    }
