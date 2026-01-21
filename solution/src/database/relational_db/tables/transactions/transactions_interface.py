from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from .transactions_table import Transaction


class TransactionInterface:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def add(self, transaction: Transaction) -> Transaction:
        self.session.add(transaction)
        return transaction
    
    async def get_by_id(self, id: UUID | str) -> Transaction | None:
        stmt = (
            select(Transaction)
            .where(Transaction.id == id)
        )
        transaction = await self.session.scalar(stmt)
        
        return transaction
