"""Декодирование команд УВМ из памяти в промежуточное представление."""

from uvm.encoder import BYTE_ORDER
from uvm.errors import InterpreterError
from uvm.instruction import Instruction
from uvm.isa import (
    BYTE_MASK,
    COMMANDS_BY_OPCODE,
    OPCODE_FIELD_NAME,
    OPCODE_MASK,
)


def find_spec(memory, address):
    """Определяет команду по коду операции в первом байте."""
    opcode = memory.read(address) & OPCODE_MASK
    spec = COMMANDS_BY_OPCODE.get(opcode)
    if spec is None:
        raise InterpreterError(f"Неизвестный код операции {opcode}", address)
    return spec


def decode(memory, address):
    """Читает команду с адреса и возвращает пару (команда, размер)."""
    spec = find_spec(memory, address)
    raw = bytes(
        memory.read(address + offset) & BYTE_MASK
        for offset in range(spec.size)
    )
    word = int.from_bytes(raw, BYTE_ORDER)
    operand = spec.operand
    fields = {
        OPCODE_FIELD_NAME: word & OPCODE_MASK,
        operand.name: (word >> operand.first_bit) & operand.max_value,
    }
    return Instruction(spec.mnemonic, fields), spec.size
