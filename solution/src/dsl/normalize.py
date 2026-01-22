from decimal import Decimal

from .tree import Node, Compare, And, Or, Not


def _format_value(value: Decimal | str) -> str:
    if isinstance(value, str):
        escaped = value.replace("'", "\\'")
        return f"'{escaped}'"
    return str(value)


def normalize(node: Node) -> str:
    if isinstance(node, Compare):
        return f"{node.field} {node.op} {_format_value(node.value)}"

    if isinstance(node, Not):
        expr = normalize(node.expr)
        if isinstance(node.expr, Compare):
            return f"NOT {expr}"
        return f"NOT ({expr})"

    if isinstance(node, And):
        parts = []
        for item in node.items:
            text = normalize(item)
            if isinstance(item, Or):
                parts.append(f"({text})")
            else:
                parts.append(text)
        return " AND ".join(parts)

    if isinstance(node, Or):
        parts = []
        for item in node.items:
            text = normalize(item)
            if isinstance(item, And):
                parts.append(f"({text})")
            else:
                parts.append(text)
        return " OR ".join(parts)

    return ""
