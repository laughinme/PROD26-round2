import hmac
import logging
from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import uuid4

import jwt

from core.config import Settings
from database.redis import CacheRepo
from database.relational_db import User, UserInterface

config = Settings()  # pyright: ignore[reportCallIssue]
logger = logging.getLogger(__name__)
RANDOM_SECRET = config.RANDOM_SECRET.encode()


class TokenService:
    def __init__(self, repo: CacheRepo, user_repo: UserInterface):
        self.repo = repo
        self.user_repo = user_repo

    async def _verify_token(self, token: str) -> dict[str, int | str] | None:
        try:
            payload = jwt.decode(token, RANDOM_SECRET, algorithms=[config.JWT_ALGO])
        except jwt.PyJWTError:
            logger.info("Failed to decode jwt")
            return None

        # jti = payload["jti"]
        # if await self.repo.exists(f"block:{jti}"):
        #     logger.info("Failed to verify JWT: this token is blocked")
        #     return None
        
        return payload

    async def issue_tokens(
        self,
        user: User,
    ) -> str:
        user_id = str(user.id)
        now = datetime.now(UTC)
        # version = int(user.auth_version)

        # jti = uuid4().hex
        access_payload = {
            "sub": user_id,
            # "jti": jti,
            # "av": version,
            "role": user.role.value,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(seconds=config.ACCESS_TTL)).timestamp()),
        }
        access = jwt.encode(access_payload, RANDOM_SECRET, algorithm=config.JWT_ALGO)

        return access

    async def verify_access(self, access_token: str) -> dict[str, int | str] | None:
        payload = await self._verify_token(access_token)
        if payload is None:
            logger.info('Failed to verify JWT: no payload or type is not "access"')
            return None

        return payload
