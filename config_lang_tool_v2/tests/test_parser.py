import pytest

from config_tool_v2.parser import parse_config
from config_tool_v2.errors import ConfigSemanticError, ConfigSyntaxError


def test_numbers():
    cfg = "(define A 10);\n(define B 999);\n"
    out = parse_config(cfg)
    assert out["A"] == 10
    assert out["B"] == 999


def test_arrays_with_dots():
    cfg = "(define A { 1 . 2 . 3 . });\n"
    out = parse_config(cfg)
    assert out["A"] == [1, 2, 3]


def test_nested_arrays():
    cfg = "(define A { 1 . { 2 . 3 . } . 4 . });\n"
    out = parse_config(cfg)
    assert out["A"] == [1, [2, 3], 4]


def test_const_ref():
    cfg = """
    (define X 7);
    (define Y { .[X]. . 2 . });
    """
    out = parse_config(cfg)
    assert out["Y"] == [7, 2]


def test_unknown_const():
    with pytest.raises(ConfigSemanticError):
        parse_config("(define A .[B].);\n")


def test_cycle():
    cfg = """
    (define A .[B].);
    (define B .[A].);
    """
    with pytest.raises(ConfigSemanticError):
        parse_config(cfg)


def test_syntax_error():
    with pytest.raises(ConfigSyntaxError):
        parse_config("(define A { 1 2 3 });\n")
