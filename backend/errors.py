"""Standard error format for the Personal Expense Tracker API.

Every error response, including 422 validation errors, uses this body:
    {"error": {"code": "...", "message": "...", "fields": []}}
"""

from typing import List, Optional
from fastapi import HTTPException


class AppError(HTTPException):
    """Application error with a standard error body."""

    def __init__(self, status_code: int, code: str, message: str, fields: Optional[List[str]] = None):
        super().__init__(
            status_code=status_code,
            detail={"error": {"code": code, "message": message, "fields": fields or []}},
        )


def validation_error(message: str, fields: Optional[List[str]] = None) -> AppError:
    return AppError(status_code=422, code="validation_error", message=message, fields=fields)


def not_found_error(resource: str) -> AppError:
    return AppError(status_code=404, code="not_found", message=f"{resource} not found", fields=[])
