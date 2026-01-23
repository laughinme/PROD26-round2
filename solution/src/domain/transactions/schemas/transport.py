from dataclasses import dataclass

from database.relational_db.tables.users.users_table import User
# from .transactions import TransactionCreateRequest

@dataclass
class EvaluateContext:
    transaction: dict
    user: User
