from decimal import Decimal

from .tree import Node, Compare, And, Or, Not


def escape(value: Decimal | str) -> str:
    if isinstance(value, str):
        escaped = value.replace("'", "\\'")
        return f"'{escaped}'"
    return str(value)


def normalize(node: Node) -> str:
    
    # Main sequence: Compare > NOT > AND > OR
    # OH DIS ACTUALLY WORKS!!
    
    priorities = {
        Compare: 1,
        Not: 2,
        And: 3,
        Or: 4,
    }
    
    if isinstance(node, Compare):
        return f"{node.field} {node.op} {escape(node.value)}"

    if isinstance(node, Not):
        expr = normalize(node.expr)
        if priorities[type(node.expr)] < priorities[type(node)]:
            return f"NOT {expr}"
        return f"NOT ({expr})"

    if isinstance(node, And):
        def remove_parents_and(values: tuple[Node, ...]) -> list[Node]:
            slurped = []
            for value in values:
                if isinstance(value, And):
                    slurped.extend(remove_parents_and(value.items))
                else:
                    slurped.append(value)
            return slurped

        items = remove_parents_and(node.items)
        parts = []
        for item in items:
            text = normalize(item)
            if priorities[type(item)] < priorities[type(node)]:
                parts.append(text)
            else:
                parts.append(f"({text})")
        return " AND ".join(parts)

    if isinstance(node, Or):
        def remove_parents_or(values: tuple[Node, ...]) -> list[Node]:
            slurped = []
            for value in values:
                if isinstance(value, Or):
                    slurped.extend(remove_parents_or(value.items))
                else:
                    slurped.append(value)
            return slurped

        items = remove_parents_or(node.items)
        parts = []
        for item in items:
            text = normalize(item)
            if priorities[type(item)] < priorities[type(node)]:
                parts.append(text)
            else:
                parts.append(f"({text})")
        return " OR ".join(parts)

    return ""
