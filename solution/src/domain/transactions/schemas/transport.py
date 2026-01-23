from dataclasses import dataclass

# Import directly from users module to avoid circular import through tables/__init__.py
from database.relational_db.tables.users.users_table import User
# from .transactions import TransactionCreateRequest

@dataclass
class EvaluateContext:
    transaction: dict
    user: User
