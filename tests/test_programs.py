"""Тесты примерных программ из каталога examples."""

import csv
from pathlib import Path

from uvm import assembler_cli, interpreter_cli
from uvm.assembler import assemble
from uvm.encoder import encode_program
from uvm.machine import Machine

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"
SOURCE_FIRST = 200
TARGET_FIRST = 300
ARRAY = [11, 22, 33, 44, 55]
ARRAY_LAST = len(ARRAY) - 1


def run_example(name):
    """Выполняет пример из examples и возвращает машину."""
    text = (EXAMPLES / name).read_text(encoding="utf-8")
    machine = Machine(encode_program(assemble(text)))
    machine.run()
    return machine


def read_cells(machine, first):
    """Читает пять ячеек массива, начиная с адреса first."""
    return [machine.memory.read(first + index) for index in range(len(ARRAY))]


def test_copy_array_source_is_filled():
    """Исходный массив заполнен значениями из программы."""
    machine = run_example("copy_array.uvm")
    assert read_cells(machine, SOURCE_FIRST) == ARRAY


def test_copy_array_is_copied():
    """Массив скопирован на новый адрес, исходный не изменён."""
    machine = run_example("copy_array.uvm")
    assert read_cells(machine, TARGET_FIRST) == ARRAY
    assert read_cells(machine, SOURCE_FIRST) == ARRAY


def test_copy_array_leaves_empty_stack():
    """После копирования на стеке ничего не остаётся."""
    assert not run_example("copy_array.uvm").stack


def test_copy_array_end_to_end(tmp_path):
    """Полный путь: ассемблер, двоичный файл, интерпретатор, CSV-дамп."""
    binary = tmp_path / "copy.bin"
    dump = tmp_path / "dump.csv"
    source = str(EXAMPLES / "copy_array.uvm")
    status = assembler_cli.main(["-i", source, "-o", str(binary)])
    assert status == assembler_cli.EXIT_OK
    args = ["-i", str(binary), "-d", str(dump), "-r",
            str(TARGET_FIRST), str(TARGET_FIRST + ARRAY_LAST)]
    assert interpreter_cli.main(args) == interpreter_cli.EXIT_OK
    with dump.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream))
    expected = [[str(TARGET_FIRST + index), str(value)]
                for index, value in enumerate(ARRAY)]
    assert rows == [["address", "value"]] + expected


SGN_INPUT = [0, 5, 2097151, 1]
SGN_OUTPUT = [0, 1, 1, 1]


def test_sgn_program_inputs():
    """Программа sgn.uvm записывает исходные данные."""
    machine = run_example("sgn.uvm")
    cells = [machine.memory.read(SOURCE_FIRST + index)
             for index in range(len(SGN_INPUT))]
    assert cells == SGN_INPUT


def test_sgn_program_results():
    """Результаты sgn() сохранены в памяти по адресам 300..303."""
    machine = run_example("sgn.uvm")
    cells = [machine.memory.read(TARGET_FIRST + index)
             for index in range(len(SGN_OUTPUT))]
    assert cells == SGN_OUTPUT
    assert not machine.stack


def test_sgn_program_dump(tmp_path):
    """Дамп памяти содержит результаты sgn()."""
    binary = tmp_path / "sgn.bin"
    dump = tmp_path / "dump.csv"
    source = str(EXAMPLES / "sgn.uvm")
    assembler_cli.main(["-i", source, "-o", str(binary)])
    last = TARGET_FIRST + len(SGN_OUTPUT) - 1
    args = ["-i", str(binary), "-d", str(dump), "-r",
            str(TARGET_FIRST), str(last)]
    assert interpreter_cli.main(args) == interpreter_cli.EXIT_OK
    with dump.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream))
    expected = [[str(TARGET_FIRST + index), str(value)]
                for index, value in enumerate(SGN_OUTPUT)]
    assert rows == [["address", "value"]] + expected
