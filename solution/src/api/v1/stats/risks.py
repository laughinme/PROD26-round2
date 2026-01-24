from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path, Query

from core.security import auth_user, require
from database.relational_db import User
from domain.errors import AppError
from domain.users import UserRole
from domain.statistics import MerchantRiskStats
from service.statistics import StatisticsService, get_statistics_service


router = APIRouter()


@router.get(
    path="/merchants/risk",
    dependencies=[Depends(require(UserRole.ADMIN))],
    description="Merchant risk stats.",
    response_model=MerchantRiskStats,
)
async def merchants_risk(
    svc: Annotated[StatisticsService, Depends(get_statistics_service)],
    from_: datetime | None = Query(None, alias="from"),
    to: datetime | None = Query(None),
    merchant_category_code: str | None = Query(None, alias="merchantCategoryCode"),
    top: int = Query(50, ge=1, le=200),
):
    merchants = await svc.get_merchants_risk(from_, to, merchant_category_code, top)
    return MerchantRiskStats(items=merchants)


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
