from fastapi import Depends

from database.relational_db import (
    FraudRulesInterface,
    TransactionInterface,
    UoW,
    UserInterface,
    get_uow,
)
from .transactions_service import TransactionService


async def get_transaction_service(
    uow: UoW = Depends(get_uow),
) -> TransactionService:
    transaction_repo = TransactionInterface(uow.session)
    user_repo = UserInterface(uow.session)
    fr_repo = FraudRulesInterface(uow.session)
    
    return TransactionService(uow, transaction_repo, user_repo, fr_repo)
