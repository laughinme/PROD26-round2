from typing import TYPE_CHECKING
from uuid import UUID, uuid4
from datetime import datetime
from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import ForeignKey, Uuid, String, Boolean, DateTime, Text, Index, Integer

from ..table_base import Base
from ..mixins import TimestampMixin


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), default=uuid4, primary_key=True)
    
    # Credentials
    email: Mapped[str] = mapped_column(String(254), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    # confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Profile info
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    
    
    # Service
    # auth_version: Mapped[int] = mapped_column(
    #     Integer, nullable=False, default=1, server_default="1"
    # )

    __table_args__ = (
        # # GIN trigram indexes for fast text search
        # Index(
        #     'users_username_trgm',
        #     'username',
        #     postgresql_using='gin',
        #     postgresql_ops={'username': 'gin_trgm_ops'}
        # ),
        # Index(
        #     'users_email_trgm',
        #     'email',
        #     postgresql_using='gin',
        #     postgresql_ops={'email': 'gin_trgm_ops'}
        # ),
    )
    
    # def bump_auth_version(self) -> None:
    #     self.auth_version = (self.auth_version or 0) + 1
