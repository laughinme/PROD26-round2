from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Compare:
    field: str
    op: str
    value: Decimal | str

@dataclass(frozen=True)
class And:
    items: tuple["Node", ...]

@dataclass(frozen=True)
class Or:
    items: tuple["Node", ...]

@dataclass(frozen=True)
class Not:
    expr: "Node"

Node = Compare | And | Or | Not

