from uuid import UUID

from core.config import config
from database.redis import CacheRepo
from domain.users import UserPatch
from database.relational_db import (
    UserInterface,
    UoW,
    User,
)


class UserService:
    def __init__(
        self,
        uow: UoW,
        user_repo: UserInterface,
        cache_repo: CacheRepo | None = None,
    ):
        self.uow = uow
        self.user_repo = user_repo
        self.cache_repo = cache_repo
        
    async def get_user(self, user_id: UUID | str) -> User | None:
        return await self.user_repo.get_by_id(user_id)
        
    async def patch_user(self, payload: UserPatch, user: User):
        data = payload.model_dump(exclude_unset=True)
        
        for field, value in data.items():
            setattr(user, field, value)
            
        await self.uow.commit()
            
        await self.uow.session.refresh(user)
        
        
    async def list_users(self, page: int, size: int) -> tuple[list[User], int]:
        
        users, total = await self.user_repo.list_users_and_total(page, size)
        return users, total
