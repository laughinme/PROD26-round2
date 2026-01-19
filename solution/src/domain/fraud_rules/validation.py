from pydantic import BaseModel, ConfigDict, Field

from .errors import DslError


class DslValidateRequest(BaseModel):

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    dsl_expression: str = Field(..., min_length=3, max_length=2000, alias="dslExpression")


class DslValidateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    is_valid: bool = Field(..., alias="isValid")
    normalized_expression: str | None = Field(None, alias="normalizedExpression")
    errors: list[DslError] = Field(...)
