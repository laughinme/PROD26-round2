from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path, Query

from core.security import auth_user, require
from database.relational_db import User
from domain.errors import AppError
from domain.users import UserRole


router = APIRouter(
    dependencies=[Depends(require(UserRole.ADMIN))],
)


@router.get(
    path="/overview",
    description="Overview metrics.",
)
async def overview(
    from_: Annotated[datetime | None, Query(..., alias="from")] = None,
    to: Annotated[datetime | None, Query(...)] = None,
):
    pass


@router.get(
    path="/transactions/timeseries",
    description="Transactions timeseries.",
)
async def timeseries(
    from_: Annotated[datetime | None, Query(..., alias="from")] = None,
    to: Annotated[datetime | None, Query(...)] = None,
    group_by: Annotated[str | None, Query(..., alias="groupBy")] = None,
    timezone: Annotated[str | None, Query(...)] = None,
    channel: Annotated[str | None, Query(...)] = None,
):
    pass


@router.get(
    path="/rules/matches",
    description="Rules match stats.",
)
async def rule_matches(
    from_: Annotated[datetime | None, Query(..., alias="from")] = None,
    to: Annotated[datetime | None, Query(...)] = None,
    top: Annotated[int | None, Query(...)] = None,
):
    pass

