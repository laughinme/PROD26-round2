from enum import StrEnum

from pydantic import BaseModel, Field, model_validator


class DslErrorCode(StrEnum):
    DSL_TOO_COMPLEX = "DSL_TOO_COMPLEX"
    DSL_UNSUPPORTED_TIER = "DSL_UNSUPPORTED_TIER"
    DSL_PARSE_ERROR = "DSL_PARSE_ERROR"
    DSL_INVALID_FIELD = "DSL_INVALID_FIELD"
    DSL_INVALID_OPERATOR = "DSL_INVALID_OPERATOR"


class DslError(BaseModel):
    code: DslErrorCode = Field(...)
    message: str = Field(...)
    position: int | None = Field(None)
    near: str | None = Field(None)

    @model_validator(mode="after")
    def validate_parse_error(self) -> "DslError":
        if self.code == DslErrorCode.DSL_PARSE_ERROR:
            if self.position is None or self.near is None:
                raise ValueError("DSL_PARSE_ERROR requires position and near")
        return self


class DslException(Exception):
    code: DslErrorCode = DslErrorCode.DSL_PARSE_ERROR

    def __init__(
        self,
        message: str,
        *,
        position: int | None = None,
        near: str | None = None,
    ):
        super().__init__(message)
        self.message = message
        self.position = position
        self.near = near

    def to_error(self) -> DslError:
        return DslError(code=self.code, message=self.message, position=self.position, near=self.near)


class DslParseError(DslException):
    code = DslErrorCode.DSL_PARSE_ERROR

    def __init__(self, message: str, *, position: int, near: str) -> None:
        super().__init__(message, position=position, near=near)


class DslInvalidField(DslException):
    code = DslErrorCode.DSL_INVALID_FIELD


class DslInvalidOperator(DslException):
    code = DslErrorCode.DSL_INVALID_OPERATOR


class DslUnsupportedTier(DslException):
    code = DslErrorCode.DSL_UNSUPPORTED_TIER


class DslTooComplex(DslException):
    code = DslErrorCode.DSL_TOO_COMPLEX
