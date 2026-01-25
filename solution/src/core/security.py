from typing import Annotated

from fastapi import Depends, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

# from database.redis import CacheRepo, get_redis
from database.relational_db import User
from service.auth import TokenService, get_token_service
from service.users import UserService, get_user_service
from domain.users import UserRole
from domain.errors import AppError

security = HTTPBearer(
    description="Access token must be passed as Bearer to authorize request",
    auto_error=False,
)


async def parse_token(
    creds: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
    token_svc: Annotated[TokenService, Depends(get_token_service)],
    request: Request,
) -> dict[str, int | str]:
    if creds is None or not creds.credentials:
        raise AppError("Not authenticated", status_code=status.HTTP_401_UNAUTHORIZED)
    payload = await token_svc.verify_access(creds.credentials)
    if payload is None:
        raise AppError("Bad access token passed", status_code=status.HTTP_401_UNAUTHORIZED)

    request.state.user_id = str(payload.get("sub"))
    
    return payload

async def auth_user(
    payload: Annotated[dict[str, int | str], Depends(parse_token)],
    svc: Annotated[UserService, Depends(get_user_service)],
) -> User:
    user_id = str(payload["sub"])
    user = await svc.get_user(user_id)
    if user is None:
        raise AppError("Not Authorized", status_code=status.HTTP_401_UNAUTHORIZED)

    return user

def require(
    *roles: UserRole,
    bypass: frozenset[UserRole] = frozenset({UserRole.ADMIN}),
):
    expected = set(roles)

    async def dependency(
        user: Annotated[User, Depends(auth_user)]
    ) -> User:
        if user.role in bypass:
            return user
        if expected and user.role not in expected:
            raise AppError("You don't have permission to do this", status_code=status.HTTP_403_FORBIDDEN)
        
        return user
        
    return dependency
