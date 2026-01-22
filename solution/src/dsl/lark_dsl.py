from lark import Lark
from lark.exceptions import UnexpectedInput

from domain.fraud_rules import DslParseError

GRAMMAR = r"""
?start: expression

?expression: term ("OR"i term)*
?term: factor ("AND"i factor)*
?factor: "NOT"i factor
       | comparison
       | "(" expression ")"

comparison: field OP value

field: CNAME ("." CNAME)*

?value: NUMBER           -> number
      | STRING           -> string

// keywords: case-insensitive
AND: /(?i)AND/
OR:  /(?i)OR/
NOT: /(?i)NOT/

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

# source = "amount > 10000 AND currency = 'RUB'"
source = "NOT (amount > 10 OR currency = 'USD')"

# tree = dsl_parser.parse("amount > 10000 AND currency = 'RUB'")
# print(tree.pretty())

try:
    tree = dsl_parser.parse(source)
    print(tree.pretty())
    
    from .transform import ToAst
    ast = ToAst().transform(tree)
    print(ast)
    
    
    
    
    
    
except UnexpectedInput as e:
    pos = int(e.pos_in_stream)
    near = source[pos:pos+12].strip()
    
    print(pos, near)
    print(e.get_context(source))
    print(e)
    
    raise DslParseError(f"Unexpected input: {near}", position=pos, near=e.get_context(source))
