"""Тестовые данные из спецификации УВМ (вариант 11)."""

SPEC_PROGRAM = (
    "push(973);\n"
    "push(mem[412]);\n"
    "mem[pop() + 10] = pop();\n"
    "push(sgn(mem[15]));\n"
)

SPEC_FIELDS = [
    {"A": 44, "B": 973},
    {"A": 81, "B": 412},
    {"A": 12, "B": 10},
    {"A": 114, "B": 15},
]

SPEC_OUTPUT_LINES = [
    "A=44, B=973",
    "A=81, B=412",
    "A=12, B=10",
    "A=114, B=15",
]

SPEC_MNEMONICS = ["LOAD_CONST", "READ_MEMORY", "WRITE_MEMORY", "SGN"]

SPEC_BYTES = [
    [0xAC, 0xE6, 0x01, 0x00],
    [0x51, 0xCE, 0x00],
    [0x0C, 0x05],
    [0xF2, 0x07, 0x00],
]

SPEC_BYTE_LINES = [
    "0xAC, 0xE6, 0x01, 0x00",
    "0x51, 0xCE, 0x00",
    "0x0C, 0x05",
    "0xF2, 0x07, 0x00",
]

SPEC_BINARY = bytes(byte for command in SPEC_BYTES for byte in command)

SPEC_SIZE_LINE = "Размер двоичного файла: 12 байт"
