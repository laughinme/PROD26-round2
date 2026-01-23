from dataclasses import dataclass

from database.relational_db.tables import User
from .transactions import TransactionCreateRequest

@dataclass
class EvaluateContext:
    transaction: TransactionCreateRequest
    user: User
