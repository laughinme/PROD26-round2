from decimal import Decimal
from lark import Transformer, Token, v_args

from .tree import Compare, And, Or, Not

class ToAbstractSyntaxTree(Transformer):
    
    # So basically we just convert the token to any type we need
    
    def number(self, children: list[Token]):
        raw = str(children[0])
        normalized = raw.replace(" ", "")
        return Decimal(normalized)

    def string(self, children: list[Token]):
        tok = children[0]
        s = str(tok)
        if len(s) >= 2 and s[0] == "'" and s[-1] == "'":
            return s[1:-1]
        return s

    # field: CNAME ("." CNAME)*
    def field(self, children: list[Token]):
        parts = [str(x) for x in children]
        print('field', parts)
        return ".".join(parts)

    # comparison = field operator value
    @v_args(meta=True)
    def comparison(self, meta, children: list[Token]):
        print('comparison', children)
        field, op, value = children
        return Compare(
            field=str(field),
            op=str(op),
            value=value,
            pos=meta.start_pos,
            end_pos=meta.end_pos,
        )

    # I dont know what to do with NOT actually

    # factor: "NOT"i factor | comparison | "(" expression ")"
    def not_factor(self, children: list[Token]):
        if len(children) == 2 and isinstance(children[0], Token):
            expr = children[1]
        else:
            expr = children[0]
        return Not(expr=expr)

    def term(self, children: list[Token]):
        # Added to prevent raw AND tokens
        nodes = [c for c in children if not (isinstance(c, Token) and str(c).upper() == "AND")]
        if len(nodes) == 1:
            return nodes[0]
        return And(items=tuple(nodes))

    def expression(self, children: list[Token]):
        nodes = [c for c in children if not (isinstance(c, Token) and str(c).upper() == "OR")]
        if len(nodes) == 1:
            return nodes[0]
        return Or(items=tuple(nodes))

    def start(self, children):
        print('start', children)
        return children[0]
