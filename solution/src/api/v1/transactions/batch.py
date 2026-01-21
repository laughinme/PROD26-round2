from typing import Annotated

from fastapi import APIRouter, Depends, status

from core.security import auth_user
from database.relational_db import User
# from domain.transactions import TransactionBatchCreateRequest, TransactionBatchResult

router = APIRouter()


@router.post(
    path="/batch",
    # response_model=TransactionBatchResult,
    status_code=status.HTTP_201_CREATED,
    description="Create batch transactions.",
)
async def create_transactions_batch(
    # payload: TransactionBatchCreateRequest,
    user: Annotated[User, Depends(auth_user)],
):
    pass
