from uuid import UUID
from datetime import UTC, datetime
from pydantic import EmailStr
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from .users_table import User


class UserInterface:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def add(self, user: User) -> User:
        self.session.add(user)
        # await self.session.flush()
        return user
    
    async def increase_last_seen_at(self, user_id: UUID | str) -> None:
        now = datetime.now(UTC)
        
        await self.session.execute(
            update(User)
            .where(User.id == user_id)
            .values(last_seen_at=func.coalesce(func.greatest(User.last_seen_at, now), now))
        )
    
    async def get_by_id(self, id: UUID | str) -> User | None:
        stmt = (
            select(User)
            .where(User.id == id)
        )
        user = await self.session.scalar(stmt)
        
        return user
    
    async def get_by_email(self, email: EmailStr) -> User | None:
        user = await self.session.scalar(
            select(User).where(User.email == email)
        )
        
        return user
    
    async def list_users_and_total(self, page: int, size: int) -> tuple[list[User], int]:
        stmt = (
            select(User, func.count().over().label('total'))
            .order_by(User.created_at.asc(), User.id.asc())
            .offset(page * size)
            .limit(size)
        )
        users = await self.session.scalars(stmt)
        total = await self.session.scalar(
            select(func.count()).select_from(User)
        )
        if total is None:
            total = 0

        return list(users.all()), total
