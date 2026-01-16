from typing import Annotated
from fastapi import APIRouter, Depends, Query

from core.security import require
# from domain.fraud_rules import FraudRuleModel, FraudRuleRole, FraudRuleCreateRequest
from service.users import UserService, get_user_service
from domain.common import PagedResponse

router = APIRouter()
