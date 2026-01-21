from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Any
from .error_codes import ErrorCode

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
