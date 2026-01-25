from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TransactionsTimePoint(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    
    bucket_start: datetime = Field(..., alias="bucketStart")
    tx_count: int = Field(..., ge=0, alias="txCount")
    gmv: float = Field(..., ge=0)
    approval_rate: float = Field(..., ge=0, le=1, alias="approvalRate")
    decline_rate: float = Field(..., ge=0, le=1, alias="declineRate")


class TransactionsTimeSeries(BaseModel):
    points: list[TransactionsTimePoint] = Field(...)
