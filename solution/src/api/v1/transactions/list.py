from typing import Annotated
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from core.security import auth_user
from domain.common import PagedResponse
from database.relational_db import User
from domain.transactions import TransactionModel, TransactionStatus
from service.transactions import TransactionService, get_transaction_service

router = APIRouter()


@router.get(
    path="/transactions",
    response_model=PagedResponse[TransactionModel],
    description="List transactions.",
)
async def list_transactions(
    user: Annotated[User, Depends(auth_user)],
    svc: Annotated[TransactionService, Depends(get_transaction_service)],
    user_id: Annotated[UUID | None, Query(..., alias="userId")] = None,
    status: Annotated[TransactionStatus | None, Query(...)] = None,
    is_fraud: Annotated[bool | None, Query(..., alias="isFraud")] = None,
    from_: Annotated[datetime | None, Query(..., alias="from")] = None,
    to: Annotated[datetime | None, Query(...)] = None,
    page: Annotated[int, Query(..., ge=0)] = 0,
    size: Annotated[int, Query(..., ge=1, le=100)] = 20,
):
    transactions, total = await svc.list_transactions(
        actor=user,
        user_id=user_id,
        status=status,
        is_fraud=is_fraud,
        from_=from_,
        to=to,
        page=page,
        size=size,
    )
    
    # print('all good')
    # print(transactions)
    # print(total)
    # print(page)
    # print(size)
    return PagedResponse[TransactionModel](
        items=[TransactionModel.model_validate(tr) for tr in transactions],
        total=total,
        page=page,
        size=size,
    )
