from uuid import UUID
from datetime import datetime, timedelta, UTC
from sqlalchemy import select, func, cast, Float
from sqlalchemy.ext.asyncio import AsyncSession

from domain.transactions import TransactionStatus, TransactionChannel
from .transactions_table import Transaction


class TransactionInterface:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def add(self, transaction: Transaction) -> Transaction:
        self.session.add(transaction)
        await self.session.flush()
        return transaction
    
    async def get_by_id(self, id: UUID | str) -> Transaction | None:
        stmt = (
            select(Transaction)
            .where(Transaction.id == id)
        )
        transaction = await self.session.scalar(stmt)
        
        return transaction

    async def list_transactions(
        self,
        *,
        user_id: UUID | None = None,
        status: TransactionStatus | None = None,
        is_fraud: bool | None = None,
        from_: datetime | None = None,
        to: datetime | None = None,
        page: int,
        size: int,
    ) -> tuple[list[Transaction], int]:
        conditions = []
        if user_id is not None:
            conditions.append(Transaction.user_id == user_id)
        if status is not None:
            conditions.append(Transaction.status == status)
        if is_fraud is not None:
            conditions.append(Transaction.is_fraud == is_fraud)
        if from_ is not None:
            conditions.append(Transaction.timestamp >= from_)
        if to is not None:
            conditions.append(Transaction.timestamp < to)

        stmt = (
            select(Transaction)
            .order_by(Transaction.timestamp.desc(), Transaction.id.desc())
            .offset(page * size)
            .limit(size)
            .where(*conditions)
        )

        transactions = await self.session.scalars(stmt)

        total = await self.session.scalar(
            select(func.count())
            .select_from(Transaction)
            .where(*conditions)
        )
        if total is None:
            total = 0

        return list(transactions.all()), total

    async def get_overview(
        self,
        from_: datetime,
        to: datetime,
        
    ) -> tuple[int, float, int, int]:
        stmt = (
            select(
                func.count(Transaction.id).label('volume'),
                func.coalesce(func.sum(Transaction.amount), 0).label('gmv'),
                func.count(Transaction.id).filter(Transaction.status == TransactionStatus.APPROVED).label('approved_count'),
                func.count(Transaction.id).filter(Transaction.status == TransactionStatus.DECLINED).label('declined_count'),
            )
            .where(
                Transaction.timestamp >= from_,
                Transaction.timestamp < to,
            )
        )
        result = await self.session.execute(stmt)
        volume, gmv, approved_count, declined_count = result.first() or (0, 0, 0, 0)
        
        return volume, gmv, approved_count, declined_count

    async def get_top_risk_merchants(
        self,
        from_: datetime,
        to: datetime,
        limit: int,
        merchant_category_code: str | None = None,
    ):
        declined = cast(func.count(Transaction.id).filter(Transaction.status == TransactionStatus.DECLINED), Float)
        total = cast(func.count(Transaction.id), Float)
        
        stmt = (
            select(
                Transaction.merchant_id,
                Transaction.merchant_category_code,
                func.count(Transaction.id).label('tx_count'),
                func.coalesce(func.sum(Transaction.amount), 0).label('gmv'),
                func.coalesce(declined / func.nullif(total, 0), 0.0).label('decline_rate'),
            )
            .where(
                Transaction.timestamp >= from_,
                Transaction.timestamp < to,
                Transaction.merchant_id.isnot(None),
            )
            .group_by(Transaction.merchant_id, Transaction.merchant_category_code)
            .order_by(
                func.coalesce(declined / func.nullif(total, 0), 0.0).desc().label('decline_rate'),
            )
            .limit(limit)
        )
        
        if merchant_category_code is not None:
            stmt = stmt.where(Transaction.merchant_category_code == merchant_category_code)
        
        result = await self.session.execute(stmt)
        merchants = result.mappings().all()
        
        return merchants

    async def get_timeseries(
        self,
        from_: datetime,
        to: datetime,
        group_by: str,
        timezone: str,
        channel: TransactionChannel | None,
    ) -> list[dict]:
        group = func.date_trunc(group_by, func.timezone(timezone, Transaction.timestamp))
        bucket_start = func.timezone(timezone, group)

        approved = func.count(Transaction.id).filter(Transaction.status == TransactionStatus.APPROVED)
        declined = func.count(Transaction.id).filter(Transaction.status == TransactionStatus.DECLINED)
        total = cast(func.count(Transaction.id), Float)

        stmt = (
            select(
                bucket_start.label('bucket_start'),
                func.count(Transaction.id).label('tx_count'),
                func.coalesce(func.sum(Transaction.amount), 0).label('gmv'),
                func.coalesce(cast(approved, Float) / func.nullif(total, 0), 0.0).label('approval_rate'),
                func.coalesce(cast(declined, Float) / func.nullif(total, 0), 0.0).label('decline_rate'),
            )
            .where(
                Transaction.timestamp >= from_,
                Transaction.timestamp < to,
            )
            .group_by(group)
            .order_by(group)
        )

        if channel is not None:
            stmt = stmt.where(Transaction.channel == channel)

        result = await self.session.execute(stmt)
        return result.mappings().all()
    
    
    async def get_risk_profile(self, user_id: UUID):
        city = Transaction.location['city'].astext

        period = datetime.now(UTC) - timedelta(hours=24)
        days_30 = datetime.now(UTC) - timedelta(days=30)

        declined = cast(func.count(Transaction.id).filter(
            Transaction.timestamp >= days_30,
            Transaction.status == TransactionStatus.DECLINED,
        ), Float)
        total = cast(func.count(Transaction.id).filter(Transaction.timestamp >= days_30), Float)
        
        decline_rate = func.coalesce(declined / func.nullif(total, 0), 0.0)
        
        stmt = (
            select(
                func.count(Transaction.id).filter(Transaction.timestamp >= period).label('tx_count_24h'),
                func.coalesce(func.sum(Transaction.amount).filter(Transaction.timestamp >= period), 0).label('gmv_24h'),
                func.count(func.distinct(Transaction.device_id)).filter(Transaction.timestamp >= period).label('distinct_devices_24h'),
                func.count(func.distinct(Transaction.ip_address)).filter(Transaction.timestamp >= period).label('distinct_ips_24h'),
                func.count(func.distinct(city)).filter(Transaction.timestamp >= period).label('distinct_cities_24h'),
                decline_rate.label('decline_rate_30d'),
                func.max(Transaction.timestamp).label('last_seen_at'),
            )
            .where(Transaction.user_id == user_id,)
        )
        
        result = await self.session.execute(stmt)
        return result.mappings().one()
    
    
    # async def decline_rate(self, user_id: UUID, period: timedelta) -> float:
    #     declined = cast(func.count(Transaction.id).filter(Transaction.status == TransactionStatus.DECLINED), Float)
    #     total = cast(func.count(Transaction.id), Float)
        
    #     stmt = (
    #         select(func.coalesce(declined / func.nullif(total, 0), 0.0).label('decline_rate'),)
    #         .where(
    #             Transaction.user_id == user_id,
    #             Transaction.timestamp >= datetime.now(UTC) - period,
    #         )
    #     )
    #     result = await self.session.scalar(stmt)
    #     if result is None:
    #         return 0.0
    #     return float(result)
    
    async def get_rule_matches(
        self,
        from_: datetime,
        to: datetime,
        top: int | None = None,
    ) -> list[dict]:
        stmt = (
            select(
                Transaction.status,
                Transaction.user_id,
                Transaction.merchant_id,
                Transaction.rule_results,
            )
            .where(
                Transaction.timestamp >= from_,
                Transaction.timestamp < to,
                Transaction.rule_results != [],
            )
        )
        result = await self.session.execute(stmt)
        return result.mappings().all()
