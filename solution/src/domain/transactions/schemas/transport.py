from pydantic import BaseModel

from database.relational_db import User
from .transactions import TransactionCreateRequest


class EvaluateContext(BaseModel):
    transaction: TransactionCreateRequest
    user: User
