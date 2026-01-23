from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from core.security import require
from domain.statistics import StatsOverview
from domain.users import UserRole
from service.statistics import StatisticsService, get_statistics_service


router = APIRouter(
    dependencies=[Depends(require(UserRole.ADMIN))],
)


@router.get(
    path="/overview",
    response_model=StatsOverview,
    description="Overview metrics.",
)
async def overview(
    svc: Annotated[StatisticsService, Depends(get_statistics_service)],
    from_: Annotated[datetime | None, Query(..., alias="from")] = None,
    to: Annotated[datetime | None, Query(...)] = None,
):
    return await svc.get_overview(from_, to)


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
