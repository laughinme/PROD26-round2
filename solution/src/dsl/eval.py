from decimal import Decimal

from domain.transactions import EvaluateContext
from .tree import Node, Compare, And, Or, Not

operators = {
    '>': lambda left, right: left > right,
    '>=': lambda left, right: left >= right,
    '<': lambda left, right: left < right,
    '<=': lambda left, right: left <= right,
    '=': lambda left, right: left == right,
    '!=': lambda left, right: left != right,
}


def evaluate_dsl(tree: Node, data: EvaluateContext) -> bool:
    if isinstance(tree, Compare):
        if tree.field.startswith('user.'):
            left = getattr(data.user, tree.field.split('.', 1)[1], None)
        else:
            print('TRANSACTION EVAL', data.transaction, tree.field, data.transaction.get(tree.field, None))
            left = data.transaction.get(tree.field, None)
        
        print('LEFT', left)
        
        if tree.field.startswith('user.') and left is None:
            return False
        
        operator = tree.op
        right = tree.value

        if isinstance(right, (Decimal, int, float)):
            if left is None:
                return False
            try:
                left = Decimal(str(left))
                # In case of something is broken
                right = Decimal(str(right))
            except Exception:
                return False
            
            func = operators.get(operator)
            if func is None:
                return False
            return func(left, right)
        

        if left is None:
            return False
        left = str(left)
        func = operators.get(operator)
        if func is None:
            return False
        return func(left, right)
        
    if isinstance(tree, Not):
        return not evaluate_dsl(tree.expr, data)
    if isinstance(tree, And):
        for x in tree.items:
            if not evaluate_dsl(x, data):
                return False
        return True
    if isinstance(tree, Or):
        for x in tree.items:
            if evaluate_dsl(x, data):
                return True
        return False

    else:
        return False
