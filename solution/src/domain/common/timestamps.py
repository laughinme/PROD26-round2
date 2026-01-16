from datetime import datetime
from pydantic import BaseModel, Field


class CreatedAtModel(BaseModel):
    created_at: datetime = Field(..., alias="createdAt")

class TimestampModel(CreatedAtModel):
    updated_at: datetime = Field(..., alias="updatedAt")
