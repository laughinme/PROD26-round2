from .lark_dsl import parse_dsl
from .transform import ToAbstractSyntaxTree
from .normalize import normalize
from .semantic import validate_tree
from domain.fraud_rules import DslParseError, DslError


def validate_expression(dsl: str) -> tuple[str | None, list[DslError]]:
    errors: list[DslError] = []
    
    try:
        tree = parse_dsl(dsl)
    except DslParseError as e:
        return None, [e.to_error()]
    
    try:
        ast = ToAbstractSyntaxTree().transform(tree)
    except Exception as e:
        errors.append(DslParseError(f"Unexpected error: {e}", position=0, near=dsl).to_error())
        return None, errors
    
    errors.extend([e.to_error() for e in validate_tree(ast)])
    
    normalized = normalize(ast)
    
    return normalized, errors
