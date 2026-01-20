from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from .error_codes import ErrorCode


class ApiError(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    code: ErrorCode
    message: str
    trace_id: str = Field(..., alias="traceId")
    timestamp: datetime
    path: str
    details: dict[str, Any] | None = None
    
class FieldError(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    field: str
    issue: str
    rejected_value: Any | None = Field(None, alias="rejectedValue")

class ValidationError(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    code: ErrorCode = Field(ErrorCode.VALIDATION_FAILED)
    message: str
    trace_id: str = Field(..., alias="traceId")
    timestamp: datetime
    path: str
    field_errors: list[FieldError] = Field(..., alias="fieldErrors")

class AppError(Exception):
    status_code: int = 500
    code: ErrorCode | None = None
    default_message: str = "Internal server error"

    def __init__(
        self,
        message: str | None = None,
        *,
        details: dict[str, Any] | None = None,
        code: ErrorCode | None = None,
        status_code: int | None = None,
    ):
        self.message = message or self.default_message
        if status_code is not None:
            self.status_code = status_code
        if code is not None:
            self.code = code
        self.details = details

    def __str__(self) -> str:
        return str(self.code)
