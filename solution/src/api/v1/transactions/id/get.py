from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path

from core.security import auth_user
from database.relational_db import User
from domain.errors import AppError
from domain.transactions import TransactionDecision
from service.transactions import TransactionService, get_transaction_service

router = APIRouter()


@router.get(
    path="/{id}",
    response_model=TransactionDecision,
    description="Get transaction by its id.",
)
async def get_transaction_by_id(
    id: Annotated[UUID, Path(...)],
    user: Annotated[User, Depends(auth_user)],
    svc: Annotated[TransactionService, Depends(get_transaction_service)],
):
    transaction = await svc.get_transaction(id, user)
    if transaction is None:
        raise AppError("Transaction not found", status_code=404)
    
    return transaction
