from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

from .merchant import MerchantRiskRow


class StatsOverview(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    
    from_: datetime = Field(..., alias="from")
    to: datetime = Field(...)
    volume: int = Field(..., ge=0)
    gmv: float = Field(..., ge=0)
    approvalRate: float = Field(..., ge=0, le=1)
    declineRate: float = Field(..., ge=0, le=1)
    topRiskMerchants: list[MerchantRiskRow] = Field(...)
