from typing import Annotated
from fastapi import APIRouter, Depends, Response

from core.config import Settings
from service.auth import CredentialsService, get_credentials_service
from domain.auth import LoginRequest, AuthResponse

settings = Settings() # pyright: ignore[reportCallIssue]
router = APIRouter()


@router.post(
    path="/login",
    response_model=AuthResponse,
    summary="Authenticate user and issue tokens",
    responses={        
        200: {'description': 'Access token is issued'},
        401: {"description": "Wrong credentials"}
    }
)
async def login_user(
    response: Response,
    payload: LoginRequest,
    svc: Annotated[CredentialsService, Depends(get_credentials_service)],
) -> AuthResponse:
    access, user = await svc.login(payload)
    
    return AuthResponse(access_token=access, expires_in=settings.ACCESS_TTL, user=user)
