from pydantic import BaseModel, Field
from datetime import datetime

from .merchant import MerchantRiskRow


class StatsOverview(BaseModel):
    from_: datetime = Field(..., alias="from", validation_alias="from_")
    to: datetime = Field(...)
    volume: int = Field(..., ge=0)
    gmv: float = Field(..., ge=0)
    approvalRate: float = Field(..., ge=0, le=1)
    declineRate: float = Field(..., ge=0, le=1)
    topRiskMerchants: list[MerchantRiskRow] = Field(...)
