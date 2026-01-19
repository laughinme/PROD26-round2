from pydantic import BaseModel, Field


class DslError(BaseModel):
    code: str = Field(...)
    message: str = Field(...)
    position: int | None = Field(None)
    near: str | None = Field(None)
