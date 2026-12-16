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
