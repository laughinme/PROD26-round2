from typing import Annotated
from fastapi import APIRouter, Depends, status

from core.security import require
from domain.users import UserRole
from domain.fraud_rules import DslValidateRequest, DslValidateResponse
from service.fraud_rules import FraudRulesService, get_fraud_rules_service

router = APIRouter()


@router.post(
    path="/",
    response_model=DslValidateResponse,
    dependencies=[Depends(require(UserRole.ADMIN))],
)
async def validate_dsl(
    payload: DslValidateRequest,
    svc: Annotated[FraudRulesService, Depends(get_fraud_rules_service)]
):
    # return await svc.validate_dsl(payload)
    return DslValidateResponse(
        isValid=True,
        normalizedExpression=None,
        errors=[],
    )
