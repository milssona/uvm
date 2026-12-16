"""Разбор текста программы на языке ассемблера УВМ.

Каждый оператор заканчивается символом ';' и соответствует одной
команде УВМ. Комментарии начинаются с '//' и идут до конца строки.
"""

import re
from dataclasses import dataclass

from uvm.errors import AssemblerError
from uvm.isa import (
    KIND_LOAD_CONST,
    KIND_READ_MEMORY,
    KIND_SGN,
    KIND_WRITE_MEMORY,
)

STATEMENT_END = ";"
COMMENT_PATTERN = re.compile(r"//[^\n]*")
HEX_PREFIX = "0x"
HEX_BASE = 16
DEC_BASE = 10
MINUS_SIGN = "-"
DEFAULT_OFFSET = 0

SPACE = r"\s*"
NUMBER = r"(-?(?:0[xX][0-9a-fA-F]+|[0-9]+))"
MEMORY_CELL = rf"mem\[{SPACE}{NUMBER}{SPACE}\]"
OFFSET_PART = rf"(?:\+{SPACE}{NUMBER}{SPACE})?"

STATEMENT_PATTERNS = (
    (KIND_LOAD_CONST, rf"push\({SPACE}{NUMBER}{SPACE}\)"),
    (KIND_READ_MEMORY, rf"push\({SPACE}{MEMORY_CELL}{SPACE}\)"),
    (
        KIND_SGN,
        rf"push\({SPACE}sgn\({SPACE}{MEMORY_CELL}{SPACE}\){SPACE}\)",
    ),
    (
        KIND_WRITE_MEMORY,
        rf"mem\[{SPACE}pop\({SPACE}\){SPACE}{OFFSET_PART}\]"
        rf"{SPACE}={SPACE}pop\({SPACE}\)",
    ),
)
COMPILED_PATTERNS = tuple(
    (kind, re.compile(text)) for kind, text in STATEMENT_PATTERNS
)


@dataclass(frozen=True)
class Statement:
    """Оператор программы: вид команды, числовой операнд и номер строки."""

    kind: str
    operand: int
    line: int


def parse_number(text):
    """Переводит запись числа (десятичную или 0x...) в целое."""
    digits = text.lstrip(MINUS_SIGN)
    prefix = digits[:len(HEX_PREFIX)].lower()
    base = HEX_BASE if prefix == HEX_PREFIX else DEC_BASE
    return int(text, base)


def _line_at(text, index):
    """Возвращает номер строки (с единицы) для позиции в тексте."""
    return text.count("\n", 0, index) + 1


def _indent(piece):
    """Возвращает число пробельных символов в начале фрагмента."""
    return len(piece) - len(piece.lstrip())


def split_statements(text):
    """Делит текст по ';' на пары (номер строки, текст оператора).

    Комментарии удаляются, но переводы строк сохраняются, поэтому
    номера строк в сообщениях об ошибках остаются точными.
    """
    clean = COMMENT_PATTERN.sub("", text)
    pieces = clean.split(STATEMENT_END)
    tail = pieces.pop()
    offset = 0
    result = []
    for piece in pieces:
        if piece.strip():
            line = _line_at(clean, offset + _indent(piece))
            result.append((line, piece))
        offset += len(piece) + len(STATEMENT_END)
    if tail.strip():
        line = _line_at(clean, offset + _indent(tail))
        raise AssemblerError("Оператор должен заканчиваться ';'", line)
    return result


def parse_statement(line, text):
    """Разбирает один оператор и возвращает Statement."""
    body = text.strip()
    for kind, pattern in COMPILED_PATTERNS:
        match = pattern.fullmatch(body)
        if match:
            number = match.group(1)
            operand = DEFAULT_OFFSET if number is None else parse_number(number)
            return Statement(kind, operand, line)
    shown = " ".join(body.split())
    raise AssemblerError(f"Неизвестный оператор: {shown}", line)


def parse(text):
    """Разбирает всю программу и возвращает список Statement."""
    return [
        parse_statement(line, piece)
        for line, piece in split_statements(text)
    ]
