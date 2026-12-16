"""Проверка примера с тестами из спецификации УВМ."""

from pathlib import Path

from spec_data import (
    SPEC_BINARY,
    SPEC_BYTE_LINES,
    SPEC_FIELDS,
    SPEC_SIZE_LINE,
)
from uvm.assembler import assemble
from uvm.assembler_cli import EXIT_OK, main
from uvm.encoder import encode_program

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "spec_tests.uvm"


def example_program():
    """Ассемблирует пример из каталога examples."""
    return assemble(EXAMPLE.read_text(encoding="utf-8"))


def test_example_fields():
    """Файл examples/spec_tests.uvm даёт поля из спецификации."""
    assert [dict(item.fields) for item in example_program()] == SPEC_FIELDS


def test_example_machine_code():
    """Машинный код примера совпадает с байтами из спецификации."""
    assert encode_program(example_program()) == SPEC_BINARY


def test_example_in_test_mode(tmp_path, capsys):
    """Режим тестирования выводит байты, как в спецификации."""
    output = tmp_path / "spec.bin"
    args = ["-i", str(EXAMPLE), "-o", str(output), "--test"]
    assert main(args) == EXIT_OK
    expected = SPEC_BYTE_LINES + [SPEC_SIZE_LINE]
    assert capsys.readouterr().out.splitlines() == expected
    assert output.read_bytes() == SPEC_BINARY
