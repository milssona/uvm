"""Тесты разбора текста ассемблера."""

import pytest

from uvm.errors import AssemblerError
from uvm.isa import (
    KIND_LOAD_CONST,
    KIND_READ_MEMORY,
    KIND_SGN,
    KIND_WRITE_MEMORY,
)
from uvm.parser import Statement, parse

SECOND_LINE = 2
OPERANDS = [1, 2]
ONE_STATEMENT = [Statement(KIND_LOAD_CONST, 973, 1)]
LINES = [1, 4, 5]
THIRD_LINE = 3

VALID_CASES = [
    ("push(973);", Statement(KIND_LOAD_CONST, 973, 1)),
    ("push(0x1F);", Statement(KIND_LOAD_CONST, 31, 1)),
    ("push(0XaB);", Statement(KIND_LOAD_CONST, 171, 1)),
    ("push(010);", Statement(KIND_LOAD_CONST, 10, 1)),
    ("push( 7 ) ;", Statement(KIND_LOAD_CONST, 7, 1)),
    ("push(-5);", Statement(KIND_LOAD_CONST, -5, 1)),
    ("push(mem[412]);", Statement(KIND_READ_MEMORY, 412, 1)),
    ("push( mem[ 0x10 ] );", Statement(KIND_READ_MEMORY, 16, 1)),
    ("push(sgn(mem[15]));", Statement(KIND_SGN, 15, 1)),
    ("push( sgn( mem[ 15 ] ) );", Statement(KIND_SGN, 15, 1)),
    ("mem[pop() + 10] = pop();", Statement(KIND_WRITE_MEMORY, 10, 1)),
    ("mem[pop()+0x1F]=pop();", Statement(KIND_WRITE_MEMORY, 31, 1)),
    ("mem[pop()] = pop();", Statement(KIND_WRITE_MEMORY, 0, 1)),
    ("mem[ pop( ) + 3 ] = pop( ) ;", Statement(KIND_WRITE_MEMORY, 3, 1)),
]

INVALID_SOURCES = [
    "push();",
    "push(a);",
    "push(1.5);",
    "push(0x);",
    "push(1)",
    "push(1) push(2);",
    "PUSH(1);",
    "pop();",
    "mem[1] = pop();",
    "mem[pop()] = 5;",
    "mem[pop() + ] = pop();",
    "mem[pop() - 1] = pop();",
    "push(sgn(1));",
    "push(sgn(mem[]));",
    "push(mem[pop()]);",
    "push(1, 2);",
    "load 5;",
]


@pytest.mark.parametrize("source, expected", VALID_CASES)
def test_valid_statements(source, expected):
    """Каждая форма оператора разбирается в нужный Statement."""
    assert parse(source) == [expected]


def test_empty_program():
    """Пустой текст и текст из пробелов - пустая программа."""
    assert parse("") == []
    assert parse("  \n\t\n") == []


def test_only_comments():
    """Текст из одних комментариев - пустая программа."""
    assert parse("// только комментарий\n// и ещё один\n") == []


def test_comment_after_statement():
    """Комментарий после оператора не мешает разбору."""
    statements = parse("push(1); // загрузка\npush(2);")
    assert [item.operand for item in statements] == OPERANDS


def test_statements_on_one_line():
    """Несколько операторов можно писать в одной строке."""
    assert len(parse("push(1); push(2); push(3);")) == len(["a", "b", "c"])


def test_statement_over_several_lines():
    """Оператор может занимать несколько строк."""
    statements = parse("push(\n  973\n);")
    assert statements == ONE_STATEMENT


def test_line_numbers():
    """Номера строк учитывают пустые строки и комментарии."""
    text = "push(1);\n\n// комментарий\npush(2);\n  push(3);"
    assert [item.line for item in parse(text)] == LINES


def test_empty_statement_is_ignored():
    """Лишняя ';' не создаёт оператора."""
    assert len(parse("push(1);;")) == len(["a"])


@pytest.mark.parametrize("source", INVALID_SOURCES)
def test_invalid_statements(source):
    """Неверный оператор приводит к AssemblerError."""
    with pytest.raises(AssemblerError):
        parse(source)


def test_error_line_of_unknown_statement():
    """Ошибка указывает строку неверного оператора."""
    with pytest.raises(AssemblerError) as info:
        parse("push(1);\n\nbad;")
    assert info.value.line == THIRD_LINE
    assert "bad" in str(info.value)


def test_error_line_of_missing_semicolon():
    """Ошибка отсутствия ';' указывает строку последнего оператора."""
    with pytest.raises(AssemblerError) as info:
        parse("push(1);\npush(2)")
    assert info.value.line == SECOND_LINE
