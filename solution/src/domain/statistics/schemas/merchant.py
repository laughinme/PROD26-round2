from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from uuid import UUID


class MerchantRiskRow(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    
    merchant_id: str = Field(..., alias="merchantId")
    merchant_category_code: str | None = Field(None, pattern=r"^\d{4}$", alias="merchantCategoryCode")
    tx_count: int = Field(..., ge=0, alias="txCount")
    gmv: float = Field(..., ge=0)
    decline_rate: float = Field(..., ge=0, le=1, alias="declineRate")

class MerchantRiskStats(BaseModel):
    items: list[MerchantRiskRow] = Field(...)

class UserRiskProfile(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    
    user_id: UUID = Field(..., alias="userId")
    tx_count_24h: int = Field(..., ge=0, alias="txCount_24h")
    gmv_24h: float = Field(..., ge=0)
    distinct_devices_24h: int = Field(..., ge=0, alias="distinctDevices_24h")
    distinct_ips_24h: int = Field(..., ge=0, alias="distinctIps_24h")
    distinct_cities_24h: int = Field(..., ge=0, alias="distinctCities_24h")
    decline_rate_30d: float = Field(..., ge=0, le=1, alias="declineRate_30d")
    last_seen_at: datetime | None = Field(None, alias="lastSeenAt")
