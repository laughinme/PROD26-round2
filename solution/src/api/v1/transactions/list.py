from typing import Annotated
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from core.security import auth_user
from domain.common import PagedResponse
from database.relational_db import User
from domain.transactions import TransactionModel, TransactionStatus

router = APIRouter()


@router.get(
    path="/transactions",
    response_model=PagedResponse[TransactionModel],
    description="List transactions.",
)
async def list_transactions(
    user: Annotated[User, Depends(auth_user)],
    user_id: Annotated[UUID | None, Query(None, alias="userId")] = None,
    status_filter: Annotated[TransactionStatus | None, Query(None, alias="status")] = None,
    is_fraud: Annotated[bool | None, Query(None, alias="isFraud")] = None,
    from_: Annotated[datetime | None, Query(None, alias="from")] = None,
    to: Annotated[datetime | None, Query(None, alias="to")] = None,
    page: Annotated[int, Query(..., ge=0)] = 0,
    size: Annotated[int, Query(..., ge=1, le=100)] = 20,
):
    pass
