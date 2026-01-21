from typing import Annotated

from fastapi import APIRouter, Depends, status

from core.security import auth_user
from database.relational_db import User
from domain.transactions import TransactionCreateRequest, TransactionDecision
from service.transactions import TransactionService, get_transaction_service

router = APIRouter()


@router.post(
    path="/transactions",
    response_model=TransactionDecision,
    status_code=status.HTTP_201_CREATED,
    description="Create transaction and run fraud checks.",
)
async def create_transaction(
    payload: TransactionCreateRequest,
    user: Annotated[User, Depends(auth_user)],
    svc: Annotated[TransactionService, Depends(get_transaction_service)],
):
    return await svc.create_transaction(payload, user)
