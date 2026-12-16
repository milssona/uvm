"""Тесты формирования машинного кода."""

import pytest

from spec_data import SPEC_BINARY, SPEC_BYTE_LINES, SPEC_BYTES, SPEC_PROGRAM
from uvm.assembler import assemble
from uvm.encoder import BYTE_ORDER, encode, encode_program, format_bytes
from uvm.instruction import Instruction
from uvm.isa import COMMANDS, COMMANDS_BY_MNEMONIC

OPERAND_SHIFT = 7
OPCODE_MASK = 0x7F


SPEC_CASES = list(zip(SPEC_PROGRAM.splitlines(), SPEC_BYTES))


@pytest.mark.parametrize("source, expected", SPEC_CASES)
def test_spec_bytes(source, expected):
    """Каждая команда кодируется в байты из спецификации."""
    instruction = assemble(source)[0]
    assert list(encode(instruction)) == expected


def test_spec_binary():
    """Вся программа из спецификации кодируется подряд."""
    assert encode_program(assemble(SPEC_PROGRAM)) == SPEC_BINARY


def test_empty_program():
    """Пустая программа даёт пустой массив байтов."""
    assert encode_program([]) == b""


@pytest.mark.parametrize("spec", COMMANDS)
def test_encoded_size(spec):
    """Размер кода равен размеру команды по спецификации."""
    instruction = Instruction(
        spec.mnemonic, {"A": spec.opcode, "B": spec.operand.max_value})
    assert len(encode(instruction)) == spec.size


@pytest.mark.parametrize("spec", COMMANDS)
@pytest.mark.parametrize("fraction", [0, 1, 2])
def test_round_trip(spec, fraction):
    """Из байтов обратно извлекаются исходные поля A и B."""
    value = spec.operand.max_value * fraction // 2
    instruction = Instruction(spec.mnemonic, {"A": spec.opcode, "B": value})
    word = int.from_bytes(encode(instruction), BYTE_ORDER)
    assert word & OPCODE_MASK == spec.opcode
    assert word >> OPERAND_SHIFT == value


def test_every_mnemonic_is_known():
    """Для каждой мнемоники есть описание команды."""
    assert sorted(COMMANDS_BY_MNEMONIC) == sorted(
        spec.mnemonic for spec in COMMANDS)


def test_format_bytes():
    """Формат вывода совпадает с записью байтов в спецификации."""
    lines = [format_bytes(bytes(command)) for command in SPEC_BYTES]
    assert lines == SPEC_BYTE_LINES


def test_format_empty():
    """Пустой массив байтов даёт пустую строку."""
    assert format_bytes(b"") == ""
