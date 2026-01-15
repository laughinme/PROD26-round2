from typing import Annotated, Literal
from fastapi import APIRouter, Depends, Response, Header

from core.config import Settings
from service.auth import CredentialsService, get_credentials_service
from domain.auth import UserRegister, AuthResponse

settings = Settings() # pyright: ignore[reportCallIssue]
router = APIRouter()


@router.post(
    path='/register',
    response_model=AuthResponse,
    status_code=201,
    responses={
        201: {'description': 'Access token is issued'},
        409: {"description": "User with provided credentials already exists"}
    }
)
async def register_user(
    response: Response,
    payload: UserRegister,
    svc: Annotated[CredentialsService, Depends(get_credentials_service)],
    # client: Literal['web', 'mobile'] = Header('web', alias='X-Client'),
) -> AuthResponse:
    access = await svc.register(payload)
    
    return AuthResponse(access_token=access)
    
