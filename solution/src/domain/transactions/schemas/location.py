from decimal import Decimal
from pydantic import BaseModel, Field, model_validator, field_serializer


class TransactionLocationModel(BaseModel):
    country: str | None = Field(None, min_length=2, max_length=2, pattern=r"^[A-Z]{2}$")
    city: str | None = Field(None, max_length=128)
    latitude: Decimal | None = Field(None, ge=-90, le=90)
    longitude: Decimal | None = Field(None, ge=-180, le=180)
    
    @model_validator(mode="after")
    def vaildator(self):
        if (self.latitude is not None and self.longitude is None) or (self.longitude is not None and self.latitude is None):
            raise ValueError("Either both coordinates must be provided or none of them")
        
        return self

    @field_serializer("latitude", "longitude")
    def serialize_coords(self, value: Decimal | None) -> float | None:
        if value is None:
            return None
        return float(value)
