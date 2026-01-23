from uuid import UUID

from database.redis import CacheRepo
from database.relational_db import (
    FraudRulesInterface,
    UoW,
    FraudRule,
)
from domain.fraud_rules import (
    FraudRuleCreate,
    FraudRuleUpdate,
    DslValidateRequest,
    DslValidateResponse,
    DslException,
)
from dsl import validate_expression
from sqlalchemy.exc import IntegrityError

from .exceptions import RuleNameAlreadyExists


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
        
    async def get_fraud_rule(self, id: UUID) -> FraudRule | None:
        return await self.fraud_rules_repo.get_by_id(id)

    async def get_fraud_rules(self) -> list[FraudRule]:
        return await self.fraud_rules_repo.list_all()
    
    async def create_fraud_rule(self, fraud_rule: FraudRuleCreate) -> FraudRule:
        print(fraud_rule.dsl_expression, 'CREATION REQUEST')
        
        rule = FraudRule(
            name=fraud_rule.name,
            description=fraud_rule.description,
            dsl_expression=fraud_rule.dsl_expression,
            enabled=fraud_rule.enabled,
            priority=fraud_rule.priority,
        )
        
        try:
            await self.fraud_rules_repo.add(rule)
            await self.uow.commit()
        except IntegrityError:
            raise RuleNameAlreadyExists()
        
        return rule

    async def validate_dsl(self, payload: DslValidateRequest) -> DslValidateResponse:
        print(payload.dsl_expression, 'VALIDATION REQUEST')
        normalized, errors = validate_expression(payload.dsl_expression)

        errored = len(errors) > 0
        if errored:
            return DslValidateResponse(
                isValid=False,
                normalizedExpression=None,
                errors=errors,
            )
        return DslValidateResponse(
            isValid=True,
            normalizedExpression=normalized,
            errors=[],
        )
    
    async def deactivate_fraud_rule(self, id: UUID) -> FraudRule | None:
        rule = await self.fraud_rules_repo.get_by_id(id)
        if rule is None:
            return None
        
        rule.enabled = False
        await self.uow.commit()
        
        return rule

    async def update_fraud_rule(self, id: UUID, fraud_rule: FraudRuleUpdate) -> FraudRule | None:
        rule = await self.fraud_rules_repo.get_by_id(id)
        if rule is None:
            return None
        
        rule.name = fraud_rule.name
        rule.description = fraud_rule.description
        rule.dsl_expression = fraud_rule.dsl_expression
        rule.enabled = fraud_rule.enabled
        rule.priority = fraud_rule.priority
        
        try:
            await self.uow.flush()
            await self.uow.commit()
        except IntegrityError:
            raise RuleNameAlreadyExists()
        
        return rule
