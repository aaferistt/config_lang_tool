from dataclasses import dataclass
from typing import Any, Dict, Set

from lark import Lark, Transformer, v_args
from lark.exceptions import UnexpectedInput, LarkError

from .errors import ConfigSyntaxError, ConfigSemanticError


_GRAMMAR = r"""
start: (_NL | stmt)*

stmt: define_stmt _NL*

define_stmt: "(" "define" NAME value ")" ";"

?value: NUMBER
      | array
      | CONST_REF

array: "{" [value ("." value)*] "."? "}"

NAME: /[a-zA-Z][a-zA-Z0-9]*/
NUMBER: /\d+/
CONST_REF: /\.\[[a-zA-Z][a-zA-Z0-9]*\]\./

%import common.NEWLINE -> _NL
%import common.WS_INLINE
%ignore WS_INLINE
"""

@dataclass
class Ref:
    name: str


@v_args(inline=True)
class _Build(Transformer):
    def start(self, *items):
        return [i for i in items if i is not None]

    def _NL(self, _):
        return None

    def NAME(self, t):
        return str(t)

    def NUMBER(self, t):
        return int(str(t))

    def array(self, *items):
        return list(items)

    def CONST_REF(self, t):
        s = str(t)          # например ".[Salary]."
        name = s[2:-2]      # "Salary"
        return Ref(name=name)


    def define_stmt(self, name, value):
        return ("define", name, value)

    def stmt(self, item):
        return item


_parser = Lark(_GRAMMAR, parser="lalr", maybe_placeholders=False)


def _resolve(value: Any, env: Dict[str, Any], stack: Set[str]) -> Any:
    if isinstance(value, Ref):
        n = value.name
        if n not in env:
            raise ConfigSemanticError(f"Неизвестная константа: {n}")
        if n in stack:
            raise ConfigSemanticError("Циклическая зависимость констант")
        stack.add(n)
        resolved = _resolve(env[n], env, stack)
        env[n] = resolved
        stack.remove(n)
        return resolved

    if isinstance(value, list):
        return [_resolve(v, env, stack) for v in value]

    return value


def parse_config(text: str) -> Dict[str, Any]:
    try:
        tree = _parser.parse(text)
    except UnexpectedInput as e:
        raise ConfigSyntaxError(f"Синтаксическая ошибка: строка {e.line}, столбец {e.column}") from e
    except LarkError as e:
        raise ConfigSyntaxError("Синтаксическая ошибка") from e

    items = _Build().transform(tree)

    env: Dict[str, Any] = {}
    for kind, name, value in items:
        env[name] = value

    for k in list(env.keys()):
        env[k] = _resolve(env[k], env, set())

    return env
