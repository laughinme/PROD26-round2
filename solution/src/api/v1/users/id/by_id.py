from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path, status

from core.security import auth_user, require
from database.relational_db import User
from domain.users import UserModel, UserRole, UserUpdateRequest
from domain.errors import AppError
from service.users import UserService, get_user_service

router = APIRouter()


@router.get(
    path="/{id}",
    response_model=UserModel,
    description="Get user profile by their id.",
)
async def get_user_by_id(
    id: Annotated[UUID, Path(...)],
    actor: Annotated[User, Depends(auth_user)],
    svc: Annotated[UserService, Depends(get_user_service)],
):
    if actor.role != UserRole.ADMIN and actor.id != id:
        raise AppError("You don't have permission to do this", status_code=status.HTTP_403_FORBIDDEN)

    user = await svc.get_user(id)
    if user is None:
        raise AppError("User not found", status_code=status.HTTP_404_NOT_FOUND)

    return user


@router.put(
    path="/{id}",
    response_model=UserModel,
    description="Update user profile by their id.",
)
async def update_user_by_id(
    payload: UserUpdateRequest,
    id: Annotated[UUID, Path(...)],
    actor: Annotated[User, Depends(auth_user)],
    svc: Annotated[UserService, Depends(get_user_service)],
):
    if actor.role != UserRole.ADMIN and actor.id != id:
        raise AppError("You don't have permission to do this", status_code=status.HTTP_403_FORBIDDEN)

    user = await svc.get_user(id)
    if user is None:
        raise AppError("User not found", status_code=status.HTTP_404_NOT_FOUND)

    updated = await svc.update_user(payload, user, actor)
    return updated


@router.delete(
    path="/{id}",
    status_code=204,
    dependencies=[Depends(require(UserRole.ADMIN))],
    description="Deactivate user by their id.",
)
async def deactivate_user(
    id: Annotated[UUID, Path(...)],
    svc: Annotated[UserService, Depends(get_user_service)],
):
    user = await svc.get_user(id)
    if user is None:
        raise AppError("User not found", status_code=status.HTTP_404_NOT_FOUND)

    await svc.deactivate_user(user)
