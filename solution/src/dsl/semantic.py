from decimal import Decimal
from .tree import Node, Compare, Not, And, Or

from domain.fraud_rules import DslInvalidField, DslException, DslInvalidOperator

FIELDS = {"amount"}
OPERATORS = {">", ">=", "<", "<=", "=", "!="}

LITERALS = {"number"}

def validate_tree(tree: Node) -> list[DslException]:
    errors: list[DslException] = []

    def forward(n: Node):
        if isinstance(n, Compare):
            if n.field not in FIELDS:
                errors.append(DslInvalidField(
                    message=f"Unknown field: {n.field}",
                    position=52,
                    near='some position'
                ))
                return

            if n.op not in OPERATORS or isinstance(n.value, str):
                errors.append(DslInvalidOperator(
                    message="Invalid operator for amount field",
                    position=52,
                    near='some position'
                ))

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
