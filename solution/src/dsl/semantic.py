from decimal import Decimal

from domain.fraud_rules import DslInvalidField, DslException, DslInvalidOperator
from .tree import Node, Compare, Not, And, Or

NUMERIC_FIELDS = {"amount", "user.age"}
STRING_FIELDS = {"currency", "merchantId", "ipAddress", "deviceId", "user.region"}
ALL_FIELDS = NUMERIC_FIELDS.union(STRING_FIELDS)
OPS = {">", ">=", "<", "<=", "=", "!="}
STRING_ONLY_OPS = {"=", "!="}


def define_near(source: str, pos: int | None, end_pos: int | None = None, span: int = 12) -> str:
    if not source:
        return ""
    if pos is None:
        pos = 0
    if end_pos is not None and end_pos > pos:
        return source[pos:end_pos]
    start = max(0, pos - 5)
    end = min(len(source), pos + span)
    return source[start:end]


def validate_tree(tree: Node, source: str) -> list[DslException]:
    errors: list[DslException] = []

    def forward(n: Node):
        if isinstance(n, Compare):
            pos = n.pos
            near = define_near(source, n.pos, n.end_pos)
            if n.field not in ALL_FIELDS:
                errors.append(
                    DslInvalidField(
                        message=f"Unknown field: {n.field}",
                        position=pos or 0,
                        near=near,
                    )
                )
                return

            if n.field in NUMERIC_FIELDS:
                if n.op not in OPS or isinstance(n.value, str):
                    errors.append(
                        DslInvalidOperator(
                            message="Operator is not applicable to numeric field",
                            position=pos or 0,
                            near=near,
                        )
                    )
            else:
                if n.op not in STRING_ONLY_OPS or not isinstance(n.value, str):
                    errors.append(
                        DslInvalidOperator(
                            message="Operator is not applicable to string field",
                            position=pos or 0,
                            near=near,
                        )
                    )
            return
        
        if isinstance(n, Not):
            forward(n.expr)
            return
        
        if isinstance(n, And) or isinstance(n, Or):
            for item in n.items:
                forward(item)
            return

    forward(tree)
    return errors
