from typing import Annotated
from fastapi import APIRouter, Depends, status

from core.security import require
from domain.users import UserRole
from domain.fraud_rules import FraudRuleCreate, FraudRuleModel
from service.fraud_rules import FraudRulesService, get_fraud_rules_service

router = APIRouter()


@router.post(
    path="/fraud-rules",
    response_model=FraudRuleModel,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require(UserRole.ADMIN))],
)
async def create_fraud_rule(
    fraud_rule: FraudRuleCreate,
    svc: Annotated[FraudRulesService, Depends(get_fraud_rules_service)]
):
    return await svc.create_fraud_rule(fraud_rule)


@router.get(
    path="/fraud-rules",
    response_model=list[FraudRuleModel],
    dependencies=[Depends(require(UserRole.ADMIN))],
)
async def get_fraud_rules(
    svc: Annotated[FraudRulesService, Depends(get_fraud_rules_service)]
):
    return await svc.get_fraud_rules()
