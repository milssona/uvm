"""Проверка примера с тестами из спецификации УВМ."""

from pathlib import Path

from spec_data import SPEC_FIELDS, SPEC_OUTPUT_LINES

from uvm.assembler import assemble
from uvm.assembler_cli import EXIT_OK, main

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "spec_tests.uvm"


def test_example_fields():
    """Файл examples/spec_tests.uvm даёт поля из спецификации."""
    program = assemble(EXAMPLE.read_text(encoding="utf-8"))
    assert [dict(item.fields) for item in program] == SPEC_FIELDS


def test_example_in_test_mode(tmp_path, capsys):
    """Режим тестирования выводит значения полей, как в спецификации."""
    output = str(tmp_path / "spec.bin")
    assert main(["-i", str(EXAMPLE), "-o", output, "--test"]) == EXIT_OK
    assert capsys.readouterr().out.splitlines() == SPEC_OUTPUT_LINES
