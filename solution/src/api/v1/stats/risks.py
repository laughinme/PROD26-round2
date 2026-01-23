from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path, Query

from core.security import auth_user, require
from database.relational_db import User
from domain.errors import AppError
from domain.users import UserRole


router = APIRouter()


@router.get(
    path="/merchants/risk",
    dependencies=[Depends(require(UserRole.ADMIN))],
    description="Merchant risk stats.",
)
async def merchants_risk(
    from_: Annotated[datetime | None, Query(..., alias="from")] = None,
    to: Annotated[datetime | None, Query(...)] = None,
    merchant_category_code: Annotated[str | None, Query(..., alias="merchantCategoryCode")] = None,
    top: Annotated[int | None, Query(...)] = None,
):
    pass


@router.get(
    path="/users/{id}/risk-profile",
    description="User risk profile.",
)
async def users_risk_profile(
    id: Annotated[UUID, Path(...)],
    user: Annotated[User, Depends(auth_user)],
):
    if user.role == UserRole.USER and user.id != id:
        raise AppError("You can only view your own profile", status_code=403)
    
    pass
