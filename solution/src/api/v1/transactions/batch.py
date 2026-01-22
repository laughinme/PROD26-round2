from typing import Annotated
from datetime import UTC, datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError as PydanticValidationError

from core.security import auth_user
from database.relational_db import User
from api.errors import predicament, obtain_code
from domain.errors import ApiError, AppError, ErrorCode, FieldError
from domain.transactions import (
    TransactionBatchCreateRequest,
    TransactionBatchResult,
    TransactionBatchResultItem,
    TransactionCreateRequest,
)
from service.transactions import TransactionService, get_transaction_service

router = APIRouter()


@router.post(
    path="/batch",
    response_model=TransactionBatchResult,
    status_code=status.HTTP_201_CREATED,
    description="Create batch transactions.",
)
async def create_transactions_batch(
    request: Request,
    payload: TransactionBatchCreateRequest,
    user: Annotated[User, Depends(auth_user)],
    svc: Annotated[TransactionService, Depends(get_transaction_service)],
):
    has_errors, result = await svc.batch_create_transactions(payload, user, request.url.path)

    if has_errors:
        return JSONResponse(
            status_code=207,
            content=result.model_dump(mode="json", by_alias=True, exclude_none=True),
        )
        
    return result
