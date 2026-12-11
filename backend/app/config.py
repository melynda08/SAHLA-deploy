import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
load_dotenv(PROJECT_ROOT / ".env")
DATA_DIR = BACKEND_DIR / "data"
PROCEDURES_DIR = DATA_DIR / "procedures"
DEMO_DOCUMENTS_DIR = DATA_DIR / "demo" / "documents"
DEMO_RESPONSES_DIR = DATA_DIR / "demo" / "responses"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BACKEND_DIR / 'sahla.db'}")
_storage_setting = Path(os.getenv("STORAGE_DIR", "storage")).expanduser()
STORAGE_DIR = (
    _storage_setting
    if _storage_setting.is_absolute()
    else BACKEND_DIR / _storage_setting
).resolve()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "").strip()
GEMINI_TTS_MODEL = os.getenv("GEMINI_TTS_MODEL", "").strip()
JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
JWT_ALGORITHM = "HS256"
OFFICER_TOKEN_TTL_SECONDS = 8 * 60 * 60
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true" or not GEMINI_API_KEY
CASE_TTL_HOURS = int(os.getenv("CASE_TTL_HOURS", "24"))
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]
MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_FILES_PER_DOCUMENT = 10
MAX_DOCUMENTS_PER_CASE = 15
MAX_PDF_PAGES = 20


def is_demo_mode() -> bool:
    return DEMO_MODE
