from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Compare:
    field: str
    op: str
    value: Decimal | str
    pos: int | None = None
    end_pos: int | None = None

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

