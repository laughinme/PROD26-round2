import asyncio
import logging

from sqlalchemy.exc import IntegrityError

from core.config import config, configure_logging
from core.crypto import hash_password
from database.relational_db import User, get_uow, UserInterface
from domain.users.enums import UserRole

logger = logging.getLogger(__name__)


async def ensure_admin():

    email = config.ADMIN_EMAIL.strip().lower()
    full_name = config.ADMIN_FULLNAME
    password = config.ADMIN_PASSWORD.get_secret_value()

    async for uow in get_uow():
        user_repo = UserInterface(uow.session)
        user = await user_repo.get_by_email(email)
        if user:
            logger.info("Admin user already exists: %s. Proceeding..", email)
            return

        password_hash = await hash_password(password)
        admin = User(
            email=email,
            password_hash=password_hash,
            full_name=full_name,
            role=UserRole.ADMIN,
            is_active=True,
        )
        await user_repo.add(admin)

        try:
            await uow.commit()
            logger.info("Admin user created: %s", email)
        except IntegrityError:
            logger.info("Admin user already exists: %s", email)


if __name__ == "__main__":
    configure_logging()
    asyncio.run(ensure_admin())
