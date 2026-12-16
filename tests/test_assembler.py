"""Тесты трансляции во внутреннее представление."""

import pytest

from spec_data import (
    SPEC_FIELDS,
    SPEC_MNEMONICS,
    SPEC_OUTPUT_LINES,
    SPEC_PROGRAM,
)
from uvm.assembler import assemble
from uvm.errors import AssemblerError
from uvm.instruction import Instruction, format_fields

SECOND_LINE = 2
LOAD_FIVE = {"A": 44, "B": 5}
WRITE_NO_OFFSET = {"A": 12, "B": 0}
LOAD_973 = {"A": 44, "B": 973}

BOUNDARY_ACCEPTED = [
    "push(0);",
    "push(2097151);",
    "push(mem[0]);",
    "push(mem[65535]);",
    "mem[pop()] = pop();",
    "mem[pop() + 31] = pop();",
    "push(sgn(mem[65535]));",
]

BOUNDARY_REJECTED = [
    "push(2097152);",
    "push(-1);",
    "push(mem[65536]);",
    "push(mem[-1]);",
    "mem[pop() + 32] = pop();",
    "mem[pop() + -1] = pop();",
    "push(sgn(mem[65536]));",
]


def test_spec_program_fields():
    """Поля и значения команд совпадают с тестами спецификации."""
    program = assemble(SPEC_PROGRAM)
    assert [dict(item.fields) for item in program] == SPEC_FIELDS


def test_spec_program_mnemonics():
    """Мнемоники команд соответствуют операторам."""
    program = assemble(SPEC_PROGRAM)
    assert [item.mnemonic for item in program] == SPEC_MNEMONICS


def test_spec_program_output_format():
    """Формат вывода совпадает с записью тестов в спецификации."""
    program = assemble(SPEC_PROGRAM)
    assert [format_fields(item) for item in program] == SPEC_OUTPUT_LINES


def test_field_order():
    """Поля идут в порядке A, затем B."""
    instruction = assemble("push(5);")[0]
    assert list(instruction.fields) == ["A", "B"]


def test_instruction_value():
    """Внутреннее представление - объект Instruction."""
    expected = [Instruction("LOAD_CONST", LOAD_FIVE)]
    assert assemble("push(5);") == expected


def test_write_without_offset():
    """Запись без смещения даёт B=0."""
    fields = assemble("mem[pop()] = pop();")[0].fields
    assert fields == WRITE_NO_OFFSET


def test_hex_operand():
    """Шестнадцатеричный операнд переводится в число."""
    fields = assemble("push(0x3CD);")[0].fields
    assert fields == LOAD_973


def test_empty_program():
    """Пустая программа даёт пустой список команд."""
    assert assemble("// ничего\n") == []


@pytest.mark.parametrize("source", BOUNDARY_ACCEPTED)
def test_boundary_values_accepted(source):
    """Крайние допустимые значения принимаются."""
    assert len(assemble(source)) == len(["one"])


@pytest.mark.parametrize("source", BOUNDARY_REJECTED)
def test_boundary_values_rejected(source):
    """Значения вне диапазона поля B отклоняются."""
    with pytest.raises(AssemblerError, match="вне диапазона"):
        assemble(source)


def test_range_error_has_line():
    """Ошибка диапазона содержит номер строки."""
    with pytest.raises(AssemblerError) as info:
        assemble("push(1);\npush(2097152);")
    assert info.value.line == SECOND_LINE
