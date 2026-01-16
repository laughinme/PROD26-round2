from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from domain.common import PASSWORD_REGEX
from domain.users.enums import Gender, MaritalStatus


class RegisterRequest(BaseModel):
    """Data required for user registration."""

    model_config = ConfigDict(populate_by_name=True)

    email: EmailStr = Field(...)
    password: str = Field(..., min_length=8, max_length=72, description="User password")
    full_name: str = Field(..., min_length=2, max_length=200, alias="fullName")
    region: str | None = Field(None, max_length=32)
    gender: Gender | None = Field(None)
    age: int | None = Field(None, ge=18, le=120)
    marital_status: MaritalStatus | None = Field(None, alias="maritalStatus")

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not PASSWORD_REGEX.match(value):
            raise ValueError("Password must contain at least one letter and one digit")
        return value


class LoginRequest(BaseModel):
    """Credentials used for user login."""

    email: EmailStr = Field(...)
    password: str = Field(..., min_length=8, max_length=72)
