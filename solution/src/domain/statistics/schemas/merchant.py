from pydantic import BaseModel, Field, ConfigDict


class MerchantRiskRow(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
    
    merchant_id: str = Field(..., alias="merchantId")
    merchant_category_code: str | None = Field(None, pattern=r"^\d{4}$", alias="merchantCategoryCode")
    tx_count: int = Field(..., ge=0, alias="txCount")
    gmv: float = Field(..., ge=0)
    decline_rate: float = Field(..., ge=0, le=1, alias="declineRate")

class MerchantRiskStats(BaseModel):
    items: list[MerchantRiskRow] = Field(...)
