from datetime import datetime
from uuid import UUID
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

from database.relational_db import TransactionInterface, UoW, User
from domain.errors import FieldError, raise_validation_error
from domain.statistics import (
    GroupBy,
    MerchantRiskRow,
    RuleMatchRow,
    RuleMatchStats,
    StatsOverview,
    TransactionsTimePoint,
    TransactionsTimeSeries,
    normalize_dates,
    UserRiskProfile,
)
from domain.transactions import TransactionChannel, TransactionStatus


class StatisticsService:
    def __init__(
        self,
        uow: UoW,
        transaction_repo: TransactionInterface,
    ):
        self.uow = uow
        self.transaction_repo = transaction_repo
    
    @staticmethod
    def round_amount(value: Decimal | float) -> int | float:
        normalized = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if normalized == normalized.to_integral_value():
            return int(normalized)
        return float(normalized)
    
    @staticmethod
    def round_rate(value: int | float) -> float:
        normalized = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return float(normalized)

    async def get_overview(self, from_: datetime | None, to: datetime | None) -> StatsOverview:
        from_, to = normalize_dates(from_, to)

        volume, gmv, approved_count, declined_count = await self.transaction_repo.get_overview(from_, to)
        if volume == 0:
            approval_rate = 0.0
            decline_rate = 0.0
        else:
            approval_rate = approved_count / volume
            decline_rate = declined_count / volume

        top_risk_merchants = await self.transaction_repo.get_top_risk_merchants(from_, to, limit=10)

        return StatsOverview(  # pyright: ignore[reportCallIssue]
            from_=from_,
            to=to,
            volume=volume,
            gmv=self.round_amount(gmv),
            approvalRate=self.round_rate(approval_rate),
            declineRate=self.round_rate(decline_rate),
            topRiskMerchants=[
                MerchantRiskRow(
                    merchantId=row["merchant_id"],
                    merchantCategoryCode=row.get("merchant_category_code"),
                    txCount=row["tx_count"],
                    gmv=self.round_amount(row["gmv"]),
                    declineRate=self.round_rate(row["decline_rate"]),
                )
                for row in top_risk_merchants
            ],
        )

    async def get_merchants_risk(
        self,
        from_: datetime | None,
        to: datetime | None,
        merchant_category_code: str | None,
        top: int,
    ) -> list[MerchantRiskRow]:
        from_, to = normalize_dates(from_, to)

        top_risk_merchants = await self.transaction_repo.get_top_risk_merchants(from_, to, top, merchant_category_code)

        return [
            MerchantRiskRow(
                merchantId=row["merchant_id"],
                merchantCategoryCode=row.get("merchant_category_code"),
                txCount=row["tx_count"],
                gmv=self.round_amount(row["gmv"]),
                declineRate=self.round_rate(row["decline_rate"]),
            )
            for row in top_risk_merchants
        ]

    async def get_timeseries(
        self,
        from_: datetime | None,
        to: datetime | None,
        group_by: GroupBy | None,
        timezone: str | None,
        channel: TransactionChannel | None,
    ) -> TransactionsTimeSeries:
        group = group_by or GroupBy.DAY
        tz = timezone or "UTC"
        try:
            ZoneInfo(tz)
        except Exception:
            raise_validation_error([FieldError(field="timezone", issue="invalid tz", rejectedValue=tz)])

        if group == GroupBy.HOUR:
            from_, to = normalize_dates(from_, to, gap=7, days_maximum=7)
            
        # At least support told me that "Верь в 90 дней"
        # elif group == GroupBy.WEEK:
        #     from_, to = normalize_dates(from_, to, gap=7, days_maximum=365)
        
        else:
            from_, to = normalize_dates(from_, to, gap=7, days_maximum=90)

        rows = await self.transaction_repo.get_timeseries(from_,to, group.value, tz, channel)

        points = []
        for row in rows:
            data = dict(row)
            data["gmv"] = self.round_amount(row["gmv"])
            data["approval_rate"] = self.round_rate(row["approval_rate"])
            data["decline_rate"] = self.round_rate(row["decline_rate"])
            points.append(TransactionsTimePoint.model_validate(data))

        return TransactionsTimeSeries(points=points)


    async def get_user_risk_profile(
        self,
        user: User,
    ) -> UserRiskProfile:
        risk_profile = await self.transaction_repo.get_risk_profile(user.id)
        last_seen_at = risk_profile.get('last_seen_at')
        if user.last_seen_at is not None and (last_seen_at is None or user.last_seen_at > last_seen_at):
            last_seen_at = user.last_seen_at
        
        return UserRiskProfile(
            userId=user.id,
            txCount_24h=risk_profile['tx_count_24h'],
            gmv_24h=self.round_amount(risk_profile['gmv_24h']),
            distinctDevices_24h=risk_profile['distinct_devices_24h'],
            distinctIps_24h=risk_profile['distinct_ips_24h'],
            distinctCities_24h=risk_profile['distinct_cities_24h'],
            declineRate_30d=self.round_rate(risk_profile['decline_rate_30d']),
            lastSeenAt=last_seen_at,
        )

    async def get_rule_matches(
        self,
        from_: datetime | None,
        to: datetime | None,
        top: int,
    ) -> RuleMatchStats:
        from_, to = normalize_dates(from_, to)

        rows = await self.transaction_repo.get_rule_matches(from_, to)
        declined = 0
        
        stats = {}
        for row in rows:
            if row["status"] == TransactionStatus.DECLINED:
                declined += 1

            rule_results = row.get("rule_results") or []
            for result in rule_results:
                if not result.get("matched"):
                    continue

                rule_id = str(result.get("ruleId"))
                rule_name = result.get("ruleName")
                if not rule_id or not rule_name:
                    continue

                data = stats.setdefault(
                    rule_id,
                    {
                        "rule_name": rule_name,
                        "matches": 0,
                        "unique_users": set[UUID](),
                        "unique_merchants": set[str](),
                        "declined_matches": 0,
                    },
                )
                data["matches"] += 1
                data["unique_users"].add(row["user_id"])
                if row["merchant_id"] is not None:
                    data["unique_merchants"].add(row["merchant_id"])
                if row["status"] == TransactionStatus.DECLINED:
                    data["declined_matches"] += 1

        items: list[RuleMatchRow] = list()
        for rule_id, data in stats.items():
            if declined == 0: share = 0.0
            else:
                share = data["declined_matches"] / declined

            items.append(
                RuleMatchRow(
                    ruleId=UUID(rule_id),
                    ruleName=data["rule_name"],
                    matches=data["matches"],
                    uniqueUsers=len(data["unique_users"]),
                    uniqueMerchants=len(data["unique_merchants"]),
                    shareOfDeclines=self.round_rate(share),
                )
            )

        return RuleMatchStats(items=sorted(items, key=lambda item: item.matches, reverse=True)[:top])
