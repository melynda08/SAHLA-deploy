"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.assistant import router as assistant_router
from app.api.auth import router as auth_router
from app.api.cases import router as cases_router
from app.api.documents import router as documents_router
from app.api.officer import router as officer_router
from app.api.procedures import router as procedures_router
from app.config import (
    CASE_TTL_HOURS,
    CORS_ORIGINS,
    GEMINI_MODEL,
    JWT_SECRET,
    is_demo_mode,
)
from app.database import create_db_and_tables


@asynccontextmanager
async def lifespan(application: FastAPI):
    if not is_demo_mode() and not GEMINI_MODEL:
        raise RuntimeError("Set GEMINI_MODEL before enabling live mode")
    if not is_demo_mode() and (JWT_SECRET == "change-me" or len(JWT_SECRET) < 32):
        raise RuntimeError(
            "Set a unique JWT_SECRET of at least 32 characters before live mode"
        )
    if "*" in CORS_ORIGINS:
        raise RuntimeError("Wildcard CORS origins are not allowed with credentials")
    if CASE_TTL_HOURS <= 0:
        raise RuntimeError("CASE_TTL_HOURS must be a positive integer")
    create_db_and_tables()
    yield


logger = logging.getLogger("sahla.api")

app = FastAPI(title="SAHLA API", version="1.0.1", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Case-Token"],
)
app.include_router(procedures_router, prefix="/api/v1")
app.include_router(assistant_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(officer_router, prefix="/api/v1")
app.include_router(cases_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")


@app.exception_handler(RequestValidationError)
async def request_validation_error(_request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "code": "validation_error",
                "message": {
                    "fr": "Les données envoyées sont invalides.",
                    "ar": "البيانات المرسلة غير صالحة.",
                    "darija": "المعلومات لي تبعثت ماشي صحيحة.",
                },
                "retryable": False,
                "details": None,
            }
        },
    )


@app.exception_handler(StarletteHTTPException)
async def http_error(_request: Request, exc: StarletteHTTPException):
    code = {
        400: "validation_error",
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
        405: "validation_error",
        413: "file_too_large",
        415: "unsupported_file",
    }.get(exc.status_code, "internal_error")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": code,
                "message": {
                    "fr": "Ressource introuvable."
                    if exc.status_code == 404
                    else "La requête n’a pas pu être traitée.",
                    "ar": "المورد غير موجود."
                    if exc.status_code == 404
                    else "تعذر معالجة الطلب.",
                    "darija": "ما لقيناش هذي الحاجة."
                    if exc.status_code == 404
                    else "ما قدرناش نعالجو الطلب.",
                },
                "retryable": False,
                "details": None,
            }
        },
        headers=exc.headers,
    )


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "demo_mode": is_demo_mode(), "version": "1.0.1"}


@app.exception_handler(Exception)
async def unexpected_error(_request: Request, exc: Exception):
    logger.exception("Unhandled SAHLA API error", exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "internal_error",
                "message": {
                    "fr": "Une erreur interne est survenue.",
                    "ar": "حدث خطأ داخلي.",
                    "darija": "صرى خطأ داخلي.",
                },
                "retryable": True,
                "details": None,
            }
        },
    )
