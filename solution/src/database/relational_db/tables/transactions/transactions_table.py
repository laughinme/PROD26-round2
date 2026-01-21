from typing import TYPE_CHECKING
from uuid import UUID, uuid4
from datetime import datetime
from decimal import Decimal
from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import ForeignKey, Uuid, String, Boolean, DateTime, Numeric
from sqlalchemy.dialects.postgresql import JSONB, ENUM

from domain.transactions import TransactionStatus, TransactionChannel, TransactionLocationModel
from ..table_base import Base
from ..mixins import TimestampMixin


class Transaction(TimestampMixin, Base):
    __tablename__ = "transactions"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), default=uuid4, primary_key=True)
    
    user_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    amount: Mapped[Decimal] = mapped_column(Numeric(precision=11, scale=2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    status: Mapped[TransactionStatus] = mapped_column(ENUM(TransactionStatus), nullable=False)
    merchant_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    merchant_category_code: Mapped[str | None] = mapped_column(String(4), nullable=True)
    
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    
    ip_address: Mapped[str | None] = mapped_column(String(64), nullable=True)
    device_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    channel: Mapped[TransactionChannel | None] = mapped_column(ENUM(TransactionChannel), nullable=True)
    location: Mapped[TransactionLocationModel | None] = mapped_column(JSONB, nullable=True)
    
    is_fraud: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    
    rule_results: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)

    metadata_: Mapped[dict | None] = mapped_column("metadata", JSONB, nullable=True)
    
    # user: Mapped["User"] = relationship("User", back_populates="transactions")
