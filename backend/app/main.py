import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.cases import router as cases_router
from app.config import is_demo_mode
from app.database import create_db_and_tables


@asynccontextmanager
async def lifespan(application: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="SAHLA API", version="1.0.1", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Case-Token"],
)
app.include_router(cases_router, prefix="/api/v1")


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "demo_mode": is_demo_mode(), "version": "1.0.1"}
