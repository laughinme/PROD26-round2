from datetime import UTC, datetime
from sqlalchemy.exc import IntegrityError

from database.relational_db import (
    UserInterface,
    User,
    UoW,
)
from domain.auth import RegisterRequest, LoginRequest
from domain.users import UserRole
from core.config import Settings
from core.crypto import hash_password, verify_password, needs_rehash
from .exceptions import AlreadyExists, WrongCredentials, UserInactive
from ..tokens import TokenService

config = Settings() # pyright: ignore[reportCallIssue]

class CredentialsService:
    def __init__(
        self,
        uow: UoW,
        user_repo: UserInterface,
        token_service: TokenService,
    ):
        self.uow = uow
        self.user_repo = user_repo
        self.token_service = token_service
        
    @staticmethod
    async def _check_password(password: str, password_hash: str) -> bool:
        try:
            valid = await verify_password(password, password_hash)
            if not valid:
                raise WrongCredentials()
        except ValueError:
            raise WrongCredentials()
        
        return valid
        
    @staticmethod
    async def _hash_password(password: str) -> str:
        return await hash_password(password)

    @staticmethod
    def normalize_email(email: str) -> str:
        return email.strip().lower()
    
    
    async def register(
        self,
        payload: RegisterRequest,
    ) -> tuple[str, User]:
        email = self.normalize_email(payload.email)
        password_hash = await self._hash_password(payload.password)

        user = User(
            email=email,
            password_hash=password_hash,
            full_name=payload.full_name,
            region=payload.region,
            gender=payload.gender,
            age=payload.age,
            marital_status=payload.marital_status,
            role=UserRole.USER,
            is_active=True,
            last_seen_at=datetime.now(UTC),
        )
        
        try:
            await self.user_repo.add(user)
            await self.uow.flush()
            await self.uow.commit()
        except IntegrityError:
            raise AlreadyExists(email=email)
        
        await self.uow.session.refresh(user)
        
        access = await self.token_service.issue_tokens(user)
        return access, user
    
    
    async def login(
        self,
        payload: LoginRequest,
    ) -> tuple[str, User]:
        email = self.normalize_email(payload.email)
        user = await self.user_repo.get_by_email(email)
        if user is None:
            raise WrongCredentials()

        await self._check_password(payload.password, user.password_hash)

        if not user.is_active:
            raise UserInactive()
        
        if await needs_rehash(user.password_hash):
            user.password_hash = await self._hash_password(payload.password)

        await self.user_repo.increase_last_seen_at(user.id)
        await self.uow.commit()

        access = await self.token_service.issue_tokens(user)
        return access, user
