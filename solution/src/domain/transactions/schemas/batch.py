from pydantic import BaseModel, Field

from domain.errors import ApiError
from .transactions import TransactionCreateRequest, TransactionDecision


class TransactionBatchCreateRequest(BaseModel):
    items: list[TransactionCreateRequest] = Field(..., min_length=1, max_length=500)


class TransactionBatchResultItem(BaseModel):
    index: int = Field(..., ge=0)
    decision: TransactionDecision | None = Field(None)
    error: ApiError | None = Field(None)


class TransactionBatchResult(BaseModel):
    items: list[TransactionBatchResultItem] = Field(...)
