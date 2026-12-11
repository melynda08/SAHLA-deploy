"""One exception type for the AI module. The backend maps it to the contract's `Error` schema:
{"error": {"code": e.code, "message": e.message, "retryable": e.retryable, "details": null}}
with HTTP status `e.http_status`.
"""
from __future__ import annotations

from .messages import ERROR_MESSAGES


class AiModuleError(Exception):
    def __init__(self, code: str, http_status: int, retryable: bool, detail: str = ""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code  # a value of the contract's ErrorCode enum
        self.http_status = http_status
        self.retryable = retryable
        self.detail = detail  # for logs only, never shown to users

    @property
    def message(self) -> dict:
        """LocalizedText for the user."""
        return ERROR_MESSAGES.get(self.code, ERROR_MESSAGES["internal_error"])

    def to_error_body(self) -> dict:
        return {"error": {"code": self.code, "message": self.message, "retryable": self.retryable, "details": None}}


def ai_timeout(detail: str = "") -> AiModuleError:
    return AiModuleError("ai_timeout", 504, True, detail)


def ai_unavailable(detail: str = "", retryable: bool = True) -> AiModuleError:
    return AiModuleError("ai_unavailable", 502, retryable, detail)


def ai_invalid_response(detail: str = "") -> AiModuleError:
    return AiModuleError("ai_invalid_response", 502, True, detail)


def rate_limited(detail: str = "") -> AiModuleError:
    return AiModuleError("rate_limited", 429, True, detail)


def validation_error(detail: str = "") -> AiModuleError:
    return AiModuleError("validation_error", 400, False, detail)


def file_too_large(detail: str = "") -> AiModuleError:
    return AiModuleError("file_too_large", 413, False, detail)


def demo_unavailable(detail: str = "") -> AiModuleError:
    return AiModuleError("demo_mode_live_unavailable", 409, False, detail)
