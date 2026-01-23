from domain.fraud_rules import DslParseError, DslError
from domain.transactions import EvaluateContext

from .lark_dsl import parse_dsl
from .transform import ToAbstractSyntaxTree
from .normalize import normalize
from .semantic import validate_tree
from .eval import evaluate_dsl


def validate_expression(dsl: str) -> tuple[str | None, list[DslError]]:
    try:
        tree = parse_dsl(dsl)
    except DslParseError as e:
        return None, [e.to_error()]
    
    try:
        transformer = ToAbstractSyntaxTree()
        ast = transformer.transform(tree)
    except Exception as e:
        return None, [DslParseError(f"Unexpected error: {e}", position=0, near=dsl).to_error()]
    
    errors = validate_tree(ast, dsl)
    if errors:
        return None, [err.to_error() for err in errors]

    normalized = normalize(ast)
    
    return normalized, []

def evaluate_expression(dsl: str, ctx: EvaluateContext) -> bool:
    try:
        tree = parse_dsl(dsl)
        transformer = ToAbstractSyntaxTree()
        ast = transformer.transform(tree)
        errors = validate_tree(ast, dsl)
        if errors:
            return False
        
        result = evaluate_dsl(ast, ctx)
        return result
    except Exception as e:
        return False
