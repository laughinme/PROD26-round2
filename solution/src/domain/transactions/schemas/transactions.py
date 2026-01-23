from datetime import datetime, timedelta, UTC
from decimal import Decimal, ROUND_HALF_UP
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator, field_serializer, field_validator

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
    metadata_: dict | None = Field(None, serialization_alias="metadata")

    # @field_serializer("amount")
    # def serialize_amount(self, value: Decimal) -> int | float:
    #     normalized = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    #     if normalized == normalized.to_integral_value():
    #         return int(normalized)
    #     return float(normalized)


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

    @field_validator("amount", mode="before")
    @classmethod
    def round_amount(cls, value):
        try:
            decimal_value = Decimal(str(value))
        except Exception:
            return value
        return decimal_value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @model_validator(mode="after")
    def timestamp_evaluation(self):
        # i got answered
        if self.timestamp.tzinfo is None:
            self.timestamp = self.timestamp.replace(tzinfo=UTC)
            
        now = datetime.now(UTC)
        if self.timestamp > now + timedelta(minutes=5):
            raise ValueError("transaction cant be more than 5 minutes in the future")
        return self

class FraudRuleEvaluationResult(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    rule_id: UUID = Field(..., alias="ruleId")
    rule_name: str = Field(..., alias="ruleName")
    priority: int = Field(..., ge=1)
    matched: bool = Field(...)
    description: str = Field(...)
    
    # NOTE: removed in v1.0.6
    # enabled: bool = Field(...)


class TransactionDecision(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    transaction: TransactionModel = Field(...)
    rule_results: list[FraudRuleEvaluationResult] = Field(..., alias="ruleResults")
