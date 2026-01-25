from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Any
from .error_codes import ErrorCode
from .base_error import AppError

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


def raise_validation_error(field_errors: list[FieldError]) -> None:
    raise AppError(
        "Validation of some fields failed",
        status_code=422,
        details={"fieldErrors": [item.model_dump(by_alias=True) for item in field_errors]},
    )
