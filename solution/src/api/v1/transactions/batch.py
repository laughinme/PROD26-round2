from typing import Annotated
from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import JSONResponse

from core.security import auth_user
from database.relational_db import User
from domain.transactions import (
    TransactionBatchCreateRequest,
    TransactionBatchResult,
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
