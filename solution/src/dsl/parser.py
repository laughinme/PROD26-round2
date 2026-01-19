from domain.fraud_rules import DslUnsupportedTier


def normalize_expression(expression: str) -> str:
    return " ".join(expression.strip().split())


def validate_expression(expression: str) -> str:
    normalized = normalize_expression(expression)
    # print(normalized)
    raise DslUnsupportedTier("DSL tier is not supported yet")
