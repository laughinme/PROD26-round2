from domain.fraud_rules import DslParseError


def normalize_expression(expression: str) -> str:
    return " ".join(expression.strip().split())


def validate_expression(expression: str) -> str:
    normalized = normalize_expression(expression)
    # print(normalized)
    raise DslParseError("DSL tier is not supported yet", position=0, near=normalized)
