# from uuid import UUID, uuid4
# from sqlalchemy.orm import mapped_column, Mapped
# from sqlalchemy import Uuid, String, Numeric

# from ..table_base import Base
# from ..mixins import TimestampMixin


# class TransactionLocation (TimestampMixin, Base):
#     __tablename__ = "transaction_locations"

#     id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), default=uuid4, primary_key=True)
    
#     country: Mapped[str] = mapped_column(String(2), nullable=False)
#     city: Mapped[str] = mapped_column(String(128), nullable=False)
#     latitude: Mapped[float] = mapped_column(Numeric(precision=10, scale=8), nullable=False)
#     longitude: Mapped[float] = mapped_column(Numeric(precision=10, scale=8), nullable=False)
