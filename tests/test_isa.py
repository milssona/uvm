"""Тесты спецификации системы команд."""

import pytest

from uvm.isa import (
    COMMANDS,
    COMMANDS_BY_KIND,
    KIND_LOAD_CONST,
    KIND_READ_MEMORY,
    KIND_SGN,
    KIND_WRITE_MEMORY,
    Field,
)

FIELD_WIDTH_AND_LIMIT = (5, 31)
EXPECTED_LIMITS = [2097151, 65535, 31, 65535]
EXPECTED_LAYOUT = {
    KIND_LOAD_CONST: {"opcode": 44, "size": 4, "first": 7, "last": 27},
    KIND_READ_MEMORY: {"opcode": 81, "size": 3, "first": 7, "last": 22},
    KIND_WRITE_MEMORY: {"opcode": 12, "size": 2, "first": 7, "last": 11},
    KIND_SGN: {"opcode": 114, "size": 3, "first": 7, "last": 22},
}


@pytest.mark.parametrize("kind", sorted(EXPECTED_LAYOUT))
def test_command_layout(kind):
    """Код операции, размер и биты поля B совпадают со спецификацией."""
    spec = COMMANDS_BY_KIND[kind]
    actual = {
        "opcode": spec.opcode,
        "size": spec.size,
        "first": spec.operand.first_bit,
        "last": spec.operand.last_bit,
    }
    assert actual == EXPECTED_LAYOUT[kind]


def test_all_commands_present():
    """В системе ровно четыре команды варианта 11."""
    assert sorted(COMMANDS_BY_KIND) == sorted(EXPECTED_LAYOUT)
    assert len(COMMANDS) == len(EXPECTED_LAYOUT)


def test_operand_limits():
    """Наибольшие значения полей B для каждой команды."""
    limits = [spec.operand.max_value for spec in COMMANDS]
    assert limits == EXPECTED_LIMITS


def test_opcodes_are_unique():
    """Коды операций не повторяются."""
    opcodes = [spec.opcode for spec in COMMANDS]
    assert len(set(opcodes)) == len(opcodes)


def test_field_width_and_limit():
    """Ширина поля и наибольшее значение вычисляются по границам."""
    field = Field("B", 7, 11)
    assert (field.width, field.max_value) == FIELD_WIDTH_AND_LIMIT
