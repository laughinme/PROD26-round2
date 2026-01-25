from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID


class RuleMatchRow(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    
    rule_id: UUID = Field(..., alias="ruleId")
    rule_name: str = Field(..., alias="ruleName")
    matches: int = Field(..., ge=0)
    unique_users: int = Field(..., ge=0, alias="uniqueUsers")
    unique_merchants: int = Field(..., ge=0, alias="uniqueMerchants")
    share_of_declines: float = Field(..., ge=0, le=1, alias="shareOfDeclines")


class RuleMatchStats(BaseModel):
    items: list[RuleMatchRow] = Field(...)
