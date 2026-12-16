"""Тесты декодирования команд из памяти."""

import pytest

from spec_data import SPEC_BYTES, SPEC_FIELDS, SPEC_MNEMONICS
from uvm.decoder import decode
from uvm.errors import InterpreterError
from uvm.memory import Memory

SMALL_SIZE = 16
UNKNOWN_OPCODE = 5
ZERO = 0
WRITE_WITH_OFFSET_ONE = {"A": 12, "B": 1}
START = 2

CASES = list(zip(SPEC_BYTES, SPEC_FIELDS, SPEC_MNEMONICS))


@pytest.mark.parametrize("code, fields, mnemonic", CASES)
def test_decode_spec_commands(code, fields, mnemonic):
    """Байты из спецификации декодируются в исходные поля."""
    memory = Memory(SMALL_SIZE)
    memory.load(bytes(code), START)
    instruction, size = decode(memory, START)
    assert (dict(instruction.fields), instruction.mnemonic, size) == (
        fields, mnemonic, len(code))


def test_unknown_opcode():
    """Неизвестный код операции - ошибка с адресом команды."""
    memory = Memory(SMALL_SIZE)
    memory.load(bytes([UNKNOWN_OPCODE]))
    with pytest.raises(InterpreterError, match="Неизвестный код") as info:
        decode(memory, 0)
    assert info.value.address == ZERO


def test_decode_ignores_high_bits_of_first_byte():
    """Старший бит первого байта относится к полю B, а не к коду."""
    memory = Memory(SMALL_SIZE)
    memory.load(bytes([0x0C | 0x80, 0x00]))
    instruction, _ = decode(memory, 0)
    assert instruction.fields == WRITE_WITH_OFFSET_ONE
