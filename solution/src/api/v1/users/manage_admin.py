from typing import Annotated
from fastapi import APIRouter, Depends, Query

from core.security import require
from domain.users import UserModel, UserRole, UserCreateRequest
from service.users import UserService, get_user_service
from domain.common import PagedResponse

router = APIRouter()


@router.get(
    path="/users",
    response_model=PagedResponse[UserModel],
    dependencies=[Depends(require(UserRole.ADMIN))],
    description="List users. Only admin can access this endpoint.",
)
async def list_users(
    svc: Annotated[UserService, Depends(get_user_service)],
    page: Annotated[int, Query(..., ge=0)] = 0,
    size: Annotated[int, Query(..., ge=1, le=100)] = 20,
):
    users, total = await svc.list_users(page, size)
    
    return PagedResponse[UserModel](
        items=[UserModel.model_validate(user) for user in users],
        total=total,
        page=page,
        size=size,
    )


@router.post(
    path="/users",
    response_model=UserModel,
    status_code=201,
    dependencies=[Depends(require(UserRole.ADMIN))],
    description="Create user. Only admin can access this endpoint.",
)
async def create_user(
    payload: UserCreateRequest,
    svc: Annotated[UserService, Depends(get_user_service)],
):
    user = await svc.create_user(payload)
    return user
