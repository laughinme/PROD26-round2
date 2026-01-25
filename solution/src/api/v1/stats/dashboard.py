from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from core.security import require
from domain.statistics import StatsOverview, GroupBy, TransactionsTimeSeries, RuleMatchStats
from domain.transactions import TransactionChannel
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
    from_: datetime | None = Query(None, alias="from"),
    to: datetime | None = Query(None),
):
    return await svc.get_overview(from_, to)


@router.get(
    path="/transactions/timeseries",
    description="Transactions timeseries.",
    response_model=TransactionsTimeSeries,
)
async def timeseries(
    svc: Annotated[StatisticsService, Depends(get_statistics_service)],
    from_: Annotated[datetime | None, Query(..., alias="from")] = None,
    to: Annotated[datetime | None, Query(...)] = None,
    group_by: Annotated[GroupBy | None, Query(..., alias="groupBy")] = None,
    timezone: Annotated[str | None, Query(...)] = None,
    channel: Annotated[TransactionChannel | None, Query(...)] = None,
):
    return await svc.get_timeseries(from_, to, group_by, timezone, channel)


@router.get(
    path="/rules/matches",
    response_model=RuleMatchStats,
    description="Rules match stats.",
)
async def rule_matches(
    svc: Annotated[StatisticsService, Depends(get_statistics_service)],
    from_: Annotated[datetime | None, Query(..., alias="from")] = None,
    to: Annotated[datetime | None, Query(...)] = None,
    top: int = Query(20, ge=1, le=100),
):
    return await svc.get_rule_matches(from_, to, top)
