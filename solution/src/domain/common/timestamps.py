from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class CreatedAtModel(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    
    created_at: datetime = Field(..., alias="createdAt")

class TimestampModel(CreatedAtModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    
    updated_at: datetime = Field(..., alias="updatedAt")
