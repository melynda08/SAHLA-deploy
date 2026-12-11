"""Create or update a seeded officer account without storing a plaintext password."""

import argparse
import getpass
import uuid
from datetime import UTC, datetime

from sqlmodel import Session, select

from app.api.auth import hash_password
from app.database import create_db_and_tables, engine
from app.models.records import OfficerRecord


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed one SAHLA officer account")
    parser.add_argument("--email", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--office", required=True)
    args = parser.parse_args()
    password = getpass.getpass("Officer password: ")
    confirmation = getpass.getpass("Confirm password: ")
    if (
        len(password) < 10
        or len(password.encode("utf-8")) > 72
        or password != confirmation
    ):
        raise SystemExit("Passwords must match and contain 10–72 UTF-8 bytes.")
    if not args.email.strip() or not args.name.strip() or not args.office.strip():
        raise SystemExit("Email, name, and office must not be empty.")

    create_db_and_tables()
    email = args.email.strip().casefold()
    with Session(engine) as session:
        officer = session.exec(
            select(OfficerRecord).where(OfficerRecord.email == email)
        ).first()
        if officer is None:
            officer = OfficerRecord(
                id=uuid.uuid4().hex,
                email=email,
                password_hash=hash_password(password),
                name=args.name.strip(),
                office=args.office.strip(),
                created_at=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            )
        else:
            officer.password_hash = hash_password(password)
            officer.name = args.name.strip()
            officer.office = args.office.strip()
        session.add(officer)
        session.commit()
    print(f"Officer account ready: {email}")


if __name__ == "__main__":
    main()
