from typing import Annotated
from fastapi import APIRouter, Depends

from core.config import config
from core.security import auth_user
from database.relational_db import User
from domain.users import UserModel, UserUpdateRequest
from service.users import UserService, get_user_service

router = APIRouter()


@router.get(
    path="/",
    response_model=UserModel,
)
async def get_profile(
    user: Annotated[User, Depends(auth_user)],
):
    return user


@router.put(
    path="/",
    response_model=UserModel,
)
async def update_profile(
    payload: UserUpdateRequest,
    user: Annotated[User, Depends(auth_user)],
    svc: Annotated[UserService, Depends(get_user_service)],
):
    user = await svc.update_user(payload, user)
    return user
