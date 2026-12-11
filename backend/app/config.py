import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
load_dotenv(PROJECT_ROOT / ".env")
DATA_DIR = BACKEND_DIR / "data"
PROCEDURES_DIR = DATA_DIR / "procedures"
DEMO_DOCUMENTS_DIR = DATA_DIR / "demo" / "documents"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BACKEND_DIR / 'sahla.db'}")
STORAGE_DIR = Path(os.getenv("STORAGE_DIR", str(BACKEND_DIR / "storage"))).expanduser().resolve()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true" or not GEMINI_API_KEY
CASE_TTL_HOURS = int(os.getenv("CASE_TTL_HOURS", "24"))
MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_FILES_PER_DOCUMENT = 10
MAX_DOCUMENTS_PER_CASE = 15
MAX_PDF_PAGES = 20


def is_demo_mode() -> bool:
    return DEMO_MODE
