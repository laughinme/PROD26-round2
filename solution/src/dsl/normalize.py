from decimal import Decimal
from .tree import Node, Compare

from domain.fraud_rules import DslInvalidField, DslException, DslInvalidOperator


def normalize(node: Node) -> str:
    if isinstance(node, Compare):
        return f"{node.field} {node.op} {str(node.value)}"
