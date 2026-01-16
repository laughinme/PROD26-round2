from pydantic import BaseModel, ConfigDict, Field

from domain.users import UserModel


class AuthResponse(BaseModel):
    """Response for authentication."""

    model_config = ConfigDict(populate_by_name=True)

    access_token: str = Field(..., alias="accessToken")
    expires_in: int = Field(..., ge=1, alias="expiresIn")
    user: UserModel = Field(...)
