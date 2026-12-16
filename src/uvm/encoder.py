"""Формирование машинного кода УВМ из промежуточного представления.

Команда собирается в одно целое число: поле A занимает младшие биты,
поле B расположено выше. Число записывается в байты от младшего
к старшему (little-endian).
"""

from uvm.isa import COMMANDS_BY_MNEMONIC, OPCODE_FIELD_NAME, OPCODE_FIRST_BIT

BYTE_ORDER = "little"
BYTE_TEMPLATE = "0x{:02X}"
BYTE_SEPARATOR = ", "


def encode(instruction):
    """Переводит команду в байты машинного кода."""
    spec = COMMANDS_BY_MNEMONIC[instruction.mnemonic]
    operand = spec.operand
    opcode = instruction.fields[OPCODE_FIELD_NAME]
    value = instruction.fields[operand.name]
    word = (opcode << OPCODE_FIRST_BIT) | (value << operand.first_bit)
    return word.to_bytes(spec.size, BYTE_ORDER)


def encode_program(program):
    """Переводит всю программу в один массив байтов."""
    return b"".join(encode(instruction) for instruction in program)


def format_bytes(code):
    """Возвращает байты в формате спецификации: 0xAC, 0xE6, 0x01."""
    return BYTE_SEPARATOR.join(BYTE_TEMPLATE.format(byte) for byte in code)
