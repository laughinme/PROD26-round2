from uuid import UUID

from database.redis import CacheRepo
from database.relational_db import (
    FraudRulesInterface,
    UoW,
    FraudRule,
)
from domain.fraud_rules import FraudRuleCreate


class FraudRulesService:
    def __init__(
        self,
        uow: UoW,
        fraud_rules_repo: FraudRulesInterface,
        cache_repo: CacheRepo | None = None,
    ):
        self.uow = uow
        self.fraud_rules_repo = fraud_rules_repo
        self.cache_repo = cache_repo
        
    async def get_fraud_rule(self, id: UUID | str) -> FraudRule | None:
        return await self.fraud_rules_repo.get_by_id(id)

    async def get_fraud_rules(self) -> list[FraudRule]:
        return await self.fraud_rules_repo.list_all()
    
    async def create_fraud_rule(self, fraud_rule: FraudRuleCreate) -> FraudRule:
        rule = FraudRule(
            name=fraud_rule.name,
            description=fraud_rule.description,
            dsl_expression=fraud_rule.dsl_expression,
            enabled=fraud_rule.enabled,
            priority=fraud_rule.priority,
        )
        # await self.uow.session.refresh(rule)
        
        return await self.fraud_rules_repo.add(rule)
