from uuid import UUID

from sqlalchemy.exc import IntegrityError

from core.crypto import hash_password
from database.redis import CacheRepo
from domain.users import UserPatch, UserCreateRequest, UserUpdateRequest, UserRole
from database.relational_db import (
    UserInterface,
    UoW,
    User,
)
from .exceptions import AlreadyExists, Forbidden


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
        
    # async def patch_user(self, payload: UserPatch, user: User):
    #     data = payload.model_dump(exclude_unset=True)
        
    #     for field, value in data.items():
    #         setattr(user, field, value)
            
    #     await self.uow.commit()
            
    #     await self.uow.session.refresh(user)
        
    async def update_user(self, payload: UserUpdateRequest, user: User, actor: User) -> User:
        data = payload.model_dump(exclude_unset=True)

        # TODO: I have to figure out if it has to raise an error or just ignore. Waiting for answer.
        if actor.role != UserRole.ADMIN:
            if "role" in data and data["role"] != user.role:
            # if "role" in data:
                raise Forbidden()
            if "is_active" in data and data["is_active"] != user.is_active:
            # if "is_active" in data:
                raise Forbidden()

        for field, value in data.items():
            setattr(user, field, value)

        await self.uow.commit()

        await self.uow.session.refresh(user)
        return user

    async def deactivate_user(self, user: User) -> bool:
        if not user.is_active:
            return False

        user.is_active = False
        await self.uow.commit()
        await self.uow.session.refresh(user)
        return True
        
    async def create_user(self, payload: UserCreateRequest) -> User:
        email = payload.email.strip().lower()
        password_hash = await hash_password(payload.password)

        user = User(
            email=email,
            password_hash=password_hash,
            full_name=payload.full_name,
            region=payload.region,
            gender=payload.gender,
            age=payload.age,
            marital_status=payload.marital_status,
            role=payload.role,
            is_active=True,
        )

        try:
            await self.user_repo.add(user)
            await self.uow.session.flush()
            await self.uow.commit()
        except IntegrityError:
            raise AlreadyExists()

        await self.uow.session.refresh(user)
        return user
        
    async def list_users(self, page: int, size: int) -> tuple[list[User], int]:
        
        users, total = await self.user_repo.list_users_and_total(page, size)
        return users, total
