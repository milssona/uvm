"""Тестовая задача: sgn() поэлементно над вектором длины 10."""

import csv
from pathlib import Path

import pytest

from uvm import assembler_cli, interpreter_cli
from uvm.assembler import assemble
from uvm.encoder import encode_program
from uvm.machine import Machine

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"
SOURCE_FIRST = 200
RESULT_FIRST = 300
LENGTH = 10
RESULT_LAST = RESULT_FIRST + LENGTH - 1

CASES = {
    "vector_sgn_mixed": (
        [0, 7, 0, 300, 0, 65535, 0, 2097151, 0, 1],
        [0, 1, 0, 1, 0, 1, 0, 1, 0, 1],
    ),
    "vector_sgn_range": (
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
        [0, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    ),
    "vector_sgn_large": (
        [2097151, 1048576, 524288, 65536, 65535, 4096, 255, 16, 2, 0],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    ),
}
NAMES = sorted(CASES)


def compile_example(name):
    """Ассемблирует пример и возвращает машинный код."""
    text = (EXAMPLES / f"{name}.uvm").read_text(encoding="utf-8")
    return encode_program(assemble(text))


def read_vector(machine, first):
    """Читает вектор длины LENGTH, начиная с адреса first."""
    return [machine.memory.read(first + index) for index in range(LENGTH)]


@pytest.mark.parametrize("name", NAMES)
def test_source_vector(name):
    """Исходный вектор заполнен данными примера."""
    machine = Machine(compile_example(name))
    machine.run()
    source, _ = CASES[name]
    assert read_vector(machine, SOURCE_FIRST) == source


@pytest.mark.parametrize("name", NAMES)
def test_result_vector(name):
    """Новый вектор содержит sgn() каждого элемента исходного."""
    machine = Machine(compile_example(name))
    machine.run()
    _, result = CASES[name]
    assert read_vector(machine, RESULT_FIRST) == result
    assert not machine.stack


@pytest.mark.parametrize("name", NAMES)
def test_program_does_not_overlap_data(name):
    """Код программы заканчивается раньше начала данных."""
    assert len(compile_example(name)) < SOURCE_FIRST


@pytest.mark.parametrize("name", NAMES)
def test_dump_of_result_vector(name, tmp_path):
    """Дамп памяти в CSV содержит новый вектор."""
    binary = tmp_path / f"{name}.bin"
    dump = tmp_path / f"{name}.csv"
    source = str(EXAMPLES / f"{name}.uvm")
    status = assembler_cli.main(["-i", source, "-o", str(binary)])
    assert status == assembler_cli.EXIT_OK
    args = ["-i", str(binary), "-d", str(dump), "-r",
            str(RESULT_FIRST), str(RESULT_LAST)]
    assert interpreter_cli.main(args) == interpreter_cli.EXIT_OK
    with dump.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream))
    expected = [[str(RESULT_FIRST + index), str(value)]
                for index, value in enumerate(CASES[name][1])]
    assert rows == [["address", "value"]] + expected
