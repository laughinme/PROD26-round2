from decimal import Decimal
from .tree import Node, Compare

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
        else:
            errors.append(DslInvalidField(
                    message=f"Unknown node type: {str(n)}",
                    position=52,
                    near='some position'
                ))
            return


    forward(tree)
    return errors
