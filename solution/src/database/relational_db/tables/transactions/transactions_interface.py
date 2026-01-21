from uuid import UUID
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from .transactions_table import Transaction
from domain.transactions import TransactionStatus


class TransactionInterface:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def add(self, transaction: Transaction) -> Transaction:
        self.session.add(transaction)
        await self.session.flush()
        return transaction
    
    async def get_by_id(self, id: UUID | str) -> Transaction | None:
        stmt = (
            select(Transaction)
            .where(Transaction.id == id)
        )
        transaction = await self.session.scalar(stmt)
        
        return transaction

    async def list_transactions(
        self,
        *,
        user_id: UUID | None = None,
        status: TransactionStatus | None = None,
        is_fraud: bool | None = None,
        from_: datetime | None = None,
        to: datetime | None = None,
        page: int,
        size: int,
    ) -> tuple[list[Transaction], int]:
        conditions = []
        if user_id is not None:
            conditions.append(Transaction.user_id == user_id)
        if status is not None:
            conditions.append(Transaction.status == status)
        if is_fraud is not None:
            conditions.append(Transaction.is_fraud == is_fraud)
        if from_ is not None:
            conditions.append(Transaction.timestamp >= from_)
        if to is not None:
            conditions.append(Transaction.timestamp < to)

        stmt = (
            select(Transaction)
            .order_by(Transaction.timestamp.desc(), Transaction.id.desc())
            .offset(page * size)
            .limit(size)
            .where(*conditions)
        )

        transactions = await self.session.scalars(stmt)

        total = await self.session.scalar(
            select(func.count())
            .select_from(Transaction)
            .where(*conditions)
        )
        if total is None:
            total = 0

        return list(transactions.all()), total
