from pydantic import BaseModel, Field


class TokenPair(BaseModel):
    access_token: str = Field(...)
