from typing import Any

from pydantic import BaseModel, Field, SkipValidation, field_validator

from domain.errors import ApiError
from .transactions import TransactionDecision, TransactionCreateRequest


class TransactionBatchCreateRequest(BaseModel):
    items: list[SkipValidation[TransactionCreateRequest]] = Field(..., min_length=1, max_length=500)
    
    # Im not exactly sure if list length will be validated, considering that SkipValidation is used
    # So ill do it manually here
    @field_validator("items")
    @classmethod
    def validate_length(cls, value: list) -> list[TransactionCreateRequest]:
        if len(value) < 1 or len(value) > 500:
            raise ValueError("Incorrect items count")
        return value


class TransactionBatchResultItem(BaseModel):
    index: int = Field(..., ge=0)
    decision: TransactionDecision | None = Field(None)
    error: ApiError | None = Field(None)


class TransactionBatchResult(BaseModel):
    items: list[TransactionBatchResultItem] = Field(...)
