from pydantic import BaseModel, Field


class AuthResponse(BaseModel):
    """Response for authentication."""

    access_token: str = Field(..., description="Access token")
    
