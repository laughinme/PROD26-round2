from domain.fraud_rules import DslInvalidField, DslException, DslInvalidOperator
from .tree import Node, Compare, Not, And, Or


def define_near(
    source: str,
    pos: int | None,
    end_pos: int | None = None,
    span: int = 12,
) -> str:
    if not source:
        return ""
    if pos is None:
        pos = 0
    if end_pos is not None and end_pos > pos:
        return source[pos:end_pos]
    start = max(0, pos - 5)
    end = min(len(source), pos + span)
    return source[start:end]


number_fields = {"amount", "user.age"}
string_fields = {"currency", "merchantId", "ipAddress", "deviceId", "user.region"}
all_fields = number_fields.union(string_fields)

operators = {">", ">=", "<", "<=", "=", "!="}
string_ops = {"=", "!="}


def validate_tree(tree: Node, source: str) -> list[DslException]:
    errors: list[DslException] = []

    def forward(node: Node):
        if isinstance(node, Compare):
            near = define_near(source, node.pos, node.end_pos)
            if node.field not in all_fields:
                errors.append(
                    DslInvalidField(
                        message=f"Unknown field: {node.field}",
                        position=node.pos or 0,
                        near=near,
                    )
                )
                return

            if node.field in number_fields:
                if node.op not in operators or isinstance(node.value, str):
                    errors.append(
                        DslInvalidOperator(
                            message="Operator cant be used with number field",
                            position=node.pos or 0,
                            near=near,
                        )
                    )
            else:
                if node.op not in string_ops or not isinstance(node.value, str):
                    errors.append(
                        DslInvalidOperator(
                            message="Operator cant be used with string field",
                            position=node.pos or 0,
                            near=near,
                        )
                    )
            return
        
        if isinstance(node, Not):
            forward(node.expr)
            return
        
        if isinstance(node, And) or isinstance(node, Or):
            for item in node.items:
                forward(item)
            return

    forward(tree)
    return errors
