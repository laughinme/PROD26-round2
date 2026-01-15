from typing import Annotated, Literal
from fastapi import APIRouter, Depends, Response, Request, Header, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


from core.config import config
from service.auth import CredentialsService, get_credentials_service
from domain.auth import UserLogin, AuthResponse

router = APIRouter()
security = HTTPBearer(
    auto_error=False, 
    description='Send refresh token as Bearer for non-browser clients'
)


@router.post(
    path="/login",
    response_model=AuthResponse,
    summary="Authenticate user and issue tokens",
    responses={        
        200: {
            'description': 'Access token is issued'
        },
        401: {"description": "Wrong credentials"}
    }
)
async def login_user(
    response: Response,
    payload: UserLogin,
    svc: Annotated[CredentialsService, Depends(get_credentials_service)],
) -> AuthResponse:
    access = await svc.login(payload)
    
    return AuthResponse(access_token=access)
