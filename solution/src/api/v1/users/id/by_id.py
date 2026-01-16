from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path, Response, status

from core.security import auth_user, require
from database.relational_db import User
from domain.users import UserModel, UserRole, UserUpdateRequest
from service.users import UserService, get_user_service

router = APIRouter()


@router.get(
    path="/",
    response_model=UserModel,
    description="Get user profile by id.",
)
async def get_user_by_id(
    id: Annotated[UUID, Path(..., description="User id")],
    actor: Annotated[User, Depends(auth_user)],
    svc: Annotated[UserService, Depends(get_user_service)],
):
    if actor.role != UserRole.ADMIN and actor.id != id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="You don't have permission to do this")

    user = await svc.get_user(id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User not found")

    return user


@router.put(
    path="/",
    response_model=UserModel,
    description="Update user profile by id.",
)
async def update_user_by_id(
    payload: UserUpdateRequest,
    id: Annotated[UUID, Path(..., description="User id")],
    actor: Annotated[User, Depends(auth_user)],
    svc: Annotated[UserService, Depends(get_user_service)],
):
    if actor.role != UserRole.ADMIN and actor.id != id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="You don't have permission to do this")

    target = await svc.get_user(id)
    if target is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User not found")

    updated = await svc.update_user(payload, target, actor)
    return updated


@router.delete(
    path="/",
    status_code=204,
    dependencies=[Depends(require(UserRole.ADMIN))],
    description="Deactivate user by id (soft delete).",
)
async def deactivate_user(
    id: Annotated[UUID, Path(..., description="User id")],
    svc: Annotated[UserService, Depends(get_user_service)],
):
    target = await svc.get_user(id)
    if target is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User not found")

    await svc.deactivate_user(target)
    return Response(status_code=204)
