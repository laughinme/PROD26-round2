from datetime import UTC, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

from database.relational_db import TransactionInterface, UoW
from domain.errors import AppError
from domain.statistics import StatsOverview, MerchantRiskRow
from utils.rfctime import to_tz_aware


def serialize_amount(value: Decimal | int | float | None) -> int | float:
    if value is None:
        return 0
    normalized = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if normalized == normalized.to_integral_value():
        return int(normalized)
    return float(normalized)


class StatisticsService:
    def __init__(
        self,
        uow: UoW,
        transaction_repo: TransactionInterface,
    ):
        self.uow = uow
        self.transaction_repo = transaction_repo
        
    @staticmethod
    def normalize_dates(
        from_: datetime | None,
        to: datetime | None,
        gap: int = 30,
    ) -> tuple[datetime, datetime]:
        to = to_tz_aware(to) if to is not None else datetime.now(UTC)
        from_ = to_tz_aware(from_) if from_ is not None else to - timedelta(days=gap)
        
        if from_ >= to:
            raise AppError("from must be less than to", status_code=422)
        if (to - from_) > timedelta(days=90):
            raise AppError("it has to be less than 90 days between from and to", status_code=422)
        
        return to, from_
        
    async def get_overview(self, from_: datetime | None, to: datetime | None) -> StatsOverview:
        to, from_ = self.normalize_dates(from_, to)
        
        volume, gmv, approved_count, declined_count = await self.transaction_repo.get_overview(from_, to)
        if volume == 0:
            approval_rate = 0.0
            decline_rate = 0.0
        else:
            approval_rate = approved_count / volume
            decline_rate = declined_count / volume

        top_risk_merchants = await self.transaction_repo.get_top_risk_merchants(from_, to, limit=10)
        
        overview = StatsOverview(  # pyright: ignore[reportCallIssue]
            from_=from_,
            to=to,
            volume=volume,
            gmv=serialize_amount(gmv),
            approvalRate=approval_rate,
            declineRate=decline_rate,
            topRiskMerchants=[
                MerchantRiskRow(
                    merchantId=row["merchant_id"],
                    merchantCategoryCode=row.get("merchant_category_code"),
                    txCount=row.get("tx_count") or 0,
                    gmv=serialize_amount(row.get("gmv")),
                    declineRate=float(row.get("decline_rate") or 0),
                )
                for row in top_risk_merchants
            ],
        )
        
        return overview

    async def get_merchants_risk(
        self,
        from_: datetime | None,
        to: datetime | None,
        merchant_category_code: str | None,
        top: int,
    ) -> list[MerchantRiskRow]:
        to, from_ = self.normalize_dates(from_, to)

        top_risk_merchants = await self.transaction_repo.get_top_risk_merchants(from_, to, top, merchant_category_code)
        
        return [
            MerchantRiskRow(
                merchantId=row["merchant_id"],
                merchantCategoryCode=row.get("merchant_category_code"),
                txCount=row.get("tx_count") or 0,
                gmv=serialize_amount(row.get("gmv")),
                declineRate=float(row.get("decline_rate") or 0),
            )
            for row in top_risk_merchants
        ]
