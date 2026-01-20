from uuid import UUID
from typing import Annotated
from fastapi import APIRouter, Depends, status, Path

from core.security import require
from domain.users import UserRole
from domain.fraud_rules import FraudRuleModel, FraudRuleUpdate
from domain.errors import AppError
from service.fraud_rules import FraudRulesService, get_fraud_rules_service

router = APIRouter()


@router.get(
    path="/{id}",
    response_model=FraudRuleModel,
    dependencies=[Depends(require(UserRole.ADMIN))],
)
async def get_fraud_rule_by_id(
    id: Annotated[UUID, Path(...)],
    svc: Annotated[FraudRulesService, Depends(get_fraud_rules_service)]
):
    rule = await svc.get_fraud_rule(id)
    if rule is None:
        raise AppError("Rule not found", status_code=status.HTTP_404_NOT_FOUND)
    
    return rule

@router.delete(
    path="/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require(UserRole.ADMIN))],
)
async def deactivate_fraud_rule(
    id: Annotated[UUID, Path(...)],
    svc: Annotated[FraudRulesService, Depends(get_fraud_rules_service)]
):
    rule = await svc.deactivate_fraud_rule(id)
    if rule is None:
        raise AppError("Rule not found", status_code=status.HTTP_404_NOT_FOUND)


@router.put(
    path="/{id}",
    response_model=FraudRuleModel,
    dependencies=[Depends(require(UserRole.ADMIN))],
)
async def update_fraud_rule(
    id: Annotated[UUID, Path(...)],
    fraud_rule: FraudRuleUpdate,
    svc: Annotated[FraudRulesService, Depends(get_fraud_rules_service)]
):
    rule = await svc.update_fraud_rule(id, fraud_rule)
    if rule is None:
        raise AppError("Rule not found", status_code=status.HTTP_404_NOT_FOUND)
    
    return rule
