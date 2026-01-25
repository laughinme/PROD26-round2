from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TransactionsTimePoint(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    
    bucketStart: datetime = Field(...)
    txCount: int = Field(..., ge=0)
    gmv: float = Field(..., ge=0)
    approvalRate: float = Field(..., ge=0, le=1)
    declineRate: float = Field(..., ge=0, le=1)


class TransactionsTimeSeries(BaseModel):
    points: list[TransactionsTimePoint] = Field(...)
