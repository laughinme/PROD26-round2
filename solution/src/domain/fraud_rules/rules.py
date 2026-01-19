from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from domain.common import TimestampModel


class FraudRuleCreate(BaseModel):

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    name: str = Field(..., min_length=3, max_length=120)
    description: str | None = Field(None, max_length=500)
    dsl_expression: str = Field(..., min_length=3, max_length=2000, alias="dslExpression")
    enabled: bool = Field(True)
    priority: int = Field(100, ge=1)

class FraudRuleModel(TimestampModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID = Field(...)
    name: str = Field(..., min_length=3, max_length=120)
    description: str | None = Field(None, max_length=500)
    dsl_expression: str = Field(..., min_length=3, max_length=2000, alias="dslExpression")
    enabled: bool = Field(True)
    priority: int = Field(100, ge=1)


class FraudRuleUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    name: str | None = Field(None, min_length=3, max_length=120)
    description: str | None = Field(None, max_length=500)
    dsl_expression: str | None = Field(None, min_length=3, max_length=2000, alias="dslExpression")
    enabled: bool | None = Field(None)
    priority: int | None = Field(None, ge=1)
