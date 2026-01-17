from fastapi import Depends

from database.redis import CacheRepo, get_redis
from database.relational_db import (
    FraudRulesInterface,
    UoW,
    get_uow,
)
from .fraud_rules_service import FraudRulesService


async def get_fraud_rules_service(
    uow: UoW = Depends(get_uow),
    redis = Depends(get_redis),
) -> FraudRulesService:
    fraud_rules_repo = FraudRulesInterface(uow.session)
    cache_repo = CacheRepo(redis) if redis else None
    return FraudRulesService(uow, fraud_rules_repo, cache_repo)
