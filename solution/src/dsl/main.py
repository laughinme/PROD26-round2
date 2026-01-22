from .lark_dsl import parse_dsl
from .transform import ToAbstractSyntaxTree
from .normalize import normalize
from domain.fraud_rules import DslParseError, DslError


def validate_expression(dsl: str) -> tuple[str | None, list[DslError]]:
    try:
        tree = parse_dsl(dsl)
    except DslParseError as e:
        return None, [e.to_error()]
    
    ast = ToAbstractSyntaxTree().transform(tree)
    normalized = normalize(ast)
    
    return normalized, []
