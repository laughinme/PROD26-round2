from fastapi import Depends

from database.relational_db import (
    UoW,
    get_uow,
    TransactionInterface
)
from .statistics_service import StatisticsService


async def get_statistics_service(
    uow: UoW = Depends(get_uow),
) -> StatisticsService:
    tr_repo = TransactionInterface(uow.session)
    
    return StatisticsService(uow, tr_repo)
