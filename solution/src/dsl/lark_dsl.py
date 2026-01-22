import time

from lark import Lark, Tree
from lark.exceptions import UnexpectedInput

from domain.fraud_rules import DslParseError

# Im not exactly sure about OR, AND & NOT here

GRAMMAR = r"""
?start: expression

?expression: term (OR term)*
?term: factor (AND factor)*
?factor: NOT factor        -> not_factor
       | comparison
       | "(" expression ")"

comparison: field OP value

field: CNAME ("." CNAME)*

?value: NUMBER           -> number
      | STRING           -> string

// keywords: case-insensitive
AND: /(?i:AND)/
OR:  /(?i:OR)/
NOT: /(?i:NOT)/

// operators
OP: ">=" | "<=" | "!=" | ">" | "<" | "="

// literals
NUMBER: DIGIT+ ("." DIGIT+)?
STRING: "'" /[^']*/ "'"

%import common.DIGIT
%import common.CNAME
%import common.WS
%ignore WS
"""

dsl_parser = Lark(
    GRAMMAR,
    parser="lalr",
    start="start",
    propagate_positions=True,
)

def parse_dsl(source: str) -> Tree:
    try:
        return dsl_parser.parse(source)
    except UnexpectedInput as e:
        pos = int(e.pos_in_stream)
        near = source[pos:pos+12].strip()
        raise DslParseError(f"Unexpected input: {near}", position=pos, near=e.get_context(source))
    except Exception as e:
        raise DslParseError(f"Unexpected error: {e}", position=0, near=source)


if __name__ == "__main__":
    # source = "amount > 10000 AND currency = 'RUB'"
    source = "((amount = 5) and user.region   = '123')  OR (amount = 10)"

    # tree = dsl_parser.parse("amount > 10000 AND currency = 'RUB'")
    # print(tree.pretty())

    try:
        time_start = time.time()
        tree = dsl_parser.parse(source)
        print(tree.pretty())
        
        
        from .transform import ToAbstractSyntaxTree
        ast = ToAbstractSyntaxTree().transform(tree)
        print(ast)
        
        from .normalize import normalize
        normalized = normalize(ast)
        print(normalized)
        
        time_end = time.time()
        print(f"Time taken: {time_end - time_start} seconds")
        
    except UnexpectedInput as e:
        pos = int(e.pos_in_stream)
        near = source[pos:pos+12].strip()
        
        print(pos, near)
        print(e.get_context(source))
        print(e)
        
        raise DslParseError(f"Unexpected input: {near}", position=pos, near=e.get_context(source))
