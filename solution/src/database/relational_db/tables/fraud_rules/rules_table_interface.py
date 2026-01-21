from uuid import UUID
from datetime import date, datetime, timedelta
from pydantic import EmailStr
from sqlalchemy import select, and_, or_, func, delete, insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .rules_table import FraudRule


class FraudRulesInterface:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def add(self, fraud_rule: FraudRule) -> FraudRule:
        self.session.add(fraud_rule)
        await self.session.flush()
        
        return fraud_rule
    
    async def get_by_id(self, id: UUID | str) -> FraudRule | None:
        stmt = (
            select(FraudRule)
            .where(FraudRule.id == id)
        )
        fraud_rule = await self.session.scalar(stmt)
        
        return fraud_rule

    async def list_all(self) -> list[FraudRule]:
        stmt = (
            select(FraudRule)
            .order_by(FraudRule.priority.asc(), FraudRule.id.asc())
        )
        rules = await self.session.scalars(stmt)
        return list(rules.all())

    async def list_active(self) -> list[FraudRule]:
        stmt = (
            select(FraudRule)
            .where(FraudRule.enabled)
            .order_by(FraudRule.priority.asc(), FraudRule.id.asc())
        )
        rules = await self.session.scalars(stmt)
        return list(rules.all())
