import os
from pathlib import Path

from sqlalchemy import inspect
from sqlalchemy.engine import make_url
from sqlmodel import Session, SQLModel, create_engine

from app.config import DATABASE_URL

_connect_args = (
    {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)
engine = create_engine(DATABASE_URL, connect_args=_connect_args, echo=False)


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)
    database = make_url(DATABASE_URL).database
    if DATABASE_URL.startswith("sqlite") and database and database != ":memory:":
        database_path = Path(database).expanduser().resolve()
        os.chmod(database_path, 0o600)
        for suffix in ("-wal", "-shm"):
            sidecar = Path(f"{database_path}{suffix}")
            if sidecar.exists():
                os.chmod(sidecar, 0o600)
    # Additive migration for databases created before ordered document pages were stored.
    if "documentfilerecord" in inspect(engine).get_table_names():
        columns = {
            column["name"]
            for column in inspect(engine).get_columns("documentfilerecord")
        }
        if "position" not in columns:
            with engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE documentfilerecord ADD COLUMN position INTEGER NOT NULL DEFAULT 0"
                )


def get_session():
    with Session(engine) as session:
        yield session
