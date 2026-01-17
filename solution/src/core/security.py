import json
from typing import Annotated, Literal

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from database.redis import CacheRepo, get_redis
from database.relational_db import User
from service.auth import TokenService, get_token_service
from service.users import UserService, get_user_service
from domain.users import UserRole

security = HTTPBearer(
    description="Access token must be passed as Bearer to authorize request"
)


async def parse_token(
    creds: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    token_svc: Annotated[TokenService, Depends(get_token_service)],
) -> dict[str, int | str]:
    payload = await token_svc.verify_access(creds.credentials)
    if payload is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Bad access token passed")
    
    return payload

async def auth_user(
    payload: Annotated[dict[str, int | str], Depends(parse_token)],
    svc: Annotated[UserService, Depends(get_user_service)],
) -> User:
    user_id = str(payload["sub"])
    user = await svc.get_user(user_id)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Not Authorized")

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
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="You don't have permission to do this")
        
        return user
        
    return dependency
