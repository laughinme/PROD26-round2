from fastapi import Depends

from database.redis import CacheRepo, get_redis
from database.relational_db import (
    UserInterface,
    UoW,
    get_uow,
)
from .user_service import UserService


async def get_user_service(
    uow: UoW = Depends(get_uow),
    redis = Depends(get_redis),
) -> UserService:
    user_repo = UserInterface(uow.session)
    cache_repo = CacheRepo(redis) if redis else None
    return UserService(uow, user_repo, cache_repo)
