from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from domain.common import CreatedAtModel
from domain.transactions.enums import TransactionChannel, TransactionStatus
from .location import TransactionLocationModel


class TransactionModel(CreatedAtModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID = Field(...)
    user_id: UUID = Field(..., alias="userId")
    amount: Decimal = Field(..., ge=Decimal("0.01"), le=Decimal("999999999.99"))
    currency: str = Field(..., pattern=r"^[A-Z]{3}$")
    status: TransactionStatus = Field(...)
    merchant_id: str | None = Field(None, max_length=64, alias="merchantId")
    merchant_category_code: str | None = Field(None, pattern=r"^\d{4}$", alias="merchantCategoryCode")
    timestamp: datetime = Field(...)
    ip_address: str | None = Field(None, max_length=64, alias="ipAddress")
    device_id: str | None = Field(None, max_length=128, alias="deviceId")
    channel: TransactionChannel | None = Field(None)
    location: TransactionLocationModel | None = Field(None)
    is_fraud: bool = Field(..., alias="isFraud")
    metadata: dict[str, Any] | None = Field(None)


class TransactionCreateRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    user_id: UUID = Field(..., alias="userId")
    amount: Decimal = Field(..., ge=Decimal("0.01"), le=Decimal("999999999.99"))
    currency: str = Field(..., pattern=r"^[A-Z]{3}$")
    merchant_id: str | None = Field(None, max_length=64, alias="merchantId")
    merchant_category_code: str | None = Field(None, pattern=r"^\d{4}$", alias="merchantCategoryCode")
    timestamp: datetime = Field(...)
    ip_address: str | None = Field(None, max_length=64, alias="ipAddress")
    device_id: str | None = Field(None, max_length=128, alias="deviceId")
    channel: TransactionChannel | None = Field(None)
    location: TransactionLocationModel | None = Field(None)
    metadata: dict[str, Any] | None = Field(None)


class FraudRuleEvaluationResult(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    rule_id: UUID = Field(..., alias="ruleId")
    rule_name: str = Field(..., alias="ruleName")
    priority: int = Field(..., ge=1)
    enabled: bool = Field(...)
    matched: bool = Field(...)
    description: str = Field(...)


class TransactionDecision(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    transaction: TransactionModel = Field(...)
    rule_results: list[FraudRuleEvaluationResult] = Field(..., alias="ruleResults")

