from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from domain.common import PASSWORD_REGEX, TimestampModel
from domain.users.enums import Gender, MaritalStatus, UserRole


class UserModel(TimestampModel):
    """User account representation."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID = Field(...)
    email: EmailStr = Field(...)
    full_name: str = Field(..., min_length=2, max_length=200, alias="fullName")
    region: str | None = Field(None, max_length=32)
    gender: Gender | None = Field(None)
    age: int | None = Field(None, ge=18, le=120)
    marital_status: MaritalStatus | None = Field(None, alias="maritalStatus")
    role: UserRole = Field(...)
    is_active: bool = Field(True, alias="isActive")


class UserCreateRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    email: EmailStr = Field(...)
    password: str = Field(
        ...,
        min_length=8,
        max_length=72,
    )
    full_name: str = Field(..., min_length=2, max_length=200, alias="fullName")
    region: str | None = Field(None, max_length=32)
    gender: Gender | None = Field(None)
    age: int | None = Field(None, ge=18, le=120)
    marital_status: MaritalStatus | None = Field(None, alias="maritalStatus")
    role: UserRole = Field(...)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not PASSWORD_REGEX.match(value):
            raise ValueError("Password must contain at least one letter and one digit")
        return value


class UserUpdateRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    full_name: str = Field(..., min_length=2, max_length=200, alias="fullName")
    region: str | None = Field(..., max_length=32)
    gender: Gender | None = Field(...)
    age: int | None = Field(..., ge=18, le=120)
    marital_status: MaritalStatus | None = Field(..., alias="maritalStatus")
    role: UserRole = Field(UserRole.USER, description="Only ADMIN can change role")
    is_active: bool = Field(True, description="Only ADMIN can change is_active", alias="isActive")


class UserPatch(UserUpdateRequest):
    """Backward-compatible alias for update payloads."""
