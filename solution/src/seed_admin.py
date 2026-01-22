import asyncio
import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from core.config import config
from core.crypto import hash_password
from database.relational_db import User, get_uow
from domain.users.enums import UserRole

logger = logging.getLogger(__name__)


async def ensure_admin() -> None:

    email = config.ADMIN_EMAIL.strip().lower()
    full_name = config.ADMIN_FULLNAME
    password = config.ADMIN_PASSWORD.get_secret_value()

    async for uow in get_uow():
        user = await uow.session.scalar(select(User).where(User.email == email))
        if user:
            logger.info("Admin user already exists: %s", email)
            return

        password_hash = await hash_password(password)
        admin = User(
            email=email,
            password_hash=password_hash,
            full_name=full_name,
            role=UserRole.ADMIN,
            is_active=True,
        )
        uow.session.add(admin)

        try:
            await uow.flush()
            logger.info("Admin user created: %s", email)
        except IntegrityError:
            await uow.session.rollback()
            logger.info("Admin user already exists: %s", email)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    asyncio.run(ensure_admin())


if __name__ == "__main__":
    main()
