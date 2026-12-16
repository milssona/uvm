"""Спецификация системы команд УВМ (вариант 11).

Каждая команда состоит из поля A (биты 0-6, код операции) и поля B
(операнд, начинается с бита 7). Размер команды в байтах определяется
последним битом поля B.
"""

from dataclasses import dataclass

BITS_PER_BYTE = 8

OPCODE_FIELD_NAME = "A"
OPERAND_FIELD_NAME = "B"
OPCODE_FIRST_BIT = 0
OPCODE_LAST_BIT = 6
OPERAND_FIRST_BIT = 7
OPCODE_WIDTH = OPCODE_LAST_BIT - OPCODE_FIRST_BIT + 1
OPCODE_MASK = (1 << OPCODE_WIDTH) - 1
BYTE_MASK = (1 << BITS_PER_BYTE) - 1

OPCODE_LOAD_CONST = 44
OPCODE_READ_MEMORY = 81
OPCODE_WRITE_MEMORY = 12
OPCODE_SGN = 114

LOAD_CONST_LAST_BIT = 27
READ_MEMORY_LAST_BIT = 22
WRITE_MEMORY_LAST_BIT = 11
SGN_LAST_BIT = 22

KIND_LOAD_CONST = "load_const"
KIND_READ_MEMORY = "read_memory"
KIND_WRITE_MEMORY = "write_memory"
KIND_SGN = "sgn"


@dataclass(frozen=True)
class Field:
    """Битовое поле команды: имя и границы (включительно)."""

    name: str
    first_bit: int
    last_bit: int

    @property
    def width(self):
        """Ширина поля в битах."""
        return self.last_bit - self.first_bit + 1

    @property
    def max_value(self):
        """Наибольшее беззнаковое значение, помещающееся в поле."""
        return (1 << self.width) - 1


@dataclass(frozen=True)
class CommandSpec:
    """Описание команды: вид, мнемоника, код операции и поле операнда."""

    kind: str
    mnemonic: str
    opcode: int
    operand: Field

    @property
    def size(self):
        """Размер команды в байтах."""
        return (self.operand.last_bit + BITS_PER_BYTE) // BITS_PER_BYTE


def make_command(kind, mnemonic, opcode, last_bit):
    """Создаёт описание команды с полем операнда B."""
    operand = Field(OPERAND_FIELD_NAME, OPERAND_FIRST_BIT, last_bit)
    return CommandSpec(kind, mnemonic, opcode, operand)


COMMANDS = (
    make_command(
        KIND_LOAD_CONST, "LOAD_CONST", OPCODE_LOAD_CONST, LOAD_CONST_LAST_BIT
    ),
    make_command(
        KIND_READ_MEMORY, "READ_MEMORY", OPCODE_READ_MEMORY,
        READ_MEMORY_LAST_BIT,
    ),
    make_command(
        KIND_WRITE_MEMORY, "WRITE_MEMORY", OPCODE_WRITE_MEMORY,
        WRITE_MEMORY_LAST_BIT,
    ),
    make_command(KIND_SGN, "SGN", OPCODE_SGN, SGN_LAST_BIT),
)

COMMANDS_BY_KIND = {spec.kind: spec for spec in COMMANDS}
COMMANDS_BY_MNEMONIC = {spec.mnemonic: spec for spec in COMMANDS}
COMMANDS_BY_OPCODE = {spec.opcode: spec for spec in COMMANDS}
