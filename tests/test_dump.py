"""Тесты дампа памяти в формате CSV."""

import csv

import pytest

from uvm.dump import dump_rows, write_dump
from uvm.errors import InterpreterError
from uvm.memory import Memory

SMALL_SIZE = 16
FIRST = 2
LAST = 5
VALUES = [10, 20, -1, 40]
ROWS = [(2, 10), (3, 20), (4, -1), (5, 40)]
FIRST_ROW = [ROWS[0]]


def filled_memory():
    """Память, в ячейки FIRST..LAST которой записаны VALUES."""
    memory = Memory(SMALL_SIZE)
    for address, value in zip(range(FIRST, LAST + 1), VALUES):
        memory.write(address, value)
    return memory


def test_dump_rows():
    """Строки дампа содержат адрес и значение каждой ячейки."""
    rows = dump_rows(filled_memory(), FIRST, LAST)
    assert rows == ROWS


def test_dump_rows_single_cell():
    """Диапазон из одной ячейки даёт одну строку."""
    assert dump_rows(filled_memory(), FIRST, FIRST) == FIRST_ROW


def test_write_dump_csv(tmp_path):
    """Файл дампа - корректный CSV с заголовком address,value."""
    target = tmp_path / "dump.csv"
    write_dump(target, filled_memory(), FIRST, LAST)
    with target.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream))
    assert rows == [
        ["address", "value"], ["2", "10"], ["3", "20"], ["4", "-1"],
        ["5", "40"],
    ]


def test_write_dump_creates_directories(tmp_path):
    """Недостающие каталоги пути дампа создаются."""
    target = tmp_path / "out" / "dump.csv"
    write_dump(target, filled_memory(), FIRST, LAST)
    assert target.is_file()


@pytest.mark.parametrize("first, last", [
    (LAST, FIRST), (-1, LAST), (FIRST, SMALL_SIZE),
])
def test_invalid_range(tmp_path, first, last):
    """Неверный диапазон - ошибка, файл не создаётся."""
    target = tmp_path / "dump.csv"
    with pytest.raises(InterpreterError):
        write_dump(target, filled_memory(), first, last)
    assert not target.exists()
