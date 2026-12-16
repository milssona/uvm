"""Дамп памяти УВМ в формате CSV."""

import csv
from pathlib import Path

from uvm.errors import InterpreterError

HEADER = ("address", "value")
ENCODING = "utf-8"
LINE_TERMINATOR = "\n"


def check_range(memory, first, last):
    """Проверяет границы диапазона адресов дампа."""
    if first > last:
        raise InterpreterError(
            f"Начало диапазона {first} больше конца {last}"
        )
    memory.check_address(first)
    memory.check_address(last)


def dump_rows(memory, first, last):
    """Возвращает пары (адрес, значение) для диапазона first..last."""
    return [(address, memory.read(address))
            for address in range(first, last + 1)]


def write_dump(path, memory, first, last):
    """Записывает значения ячеек first..last (включительно) в CSV."""
    check_range(memory, first, last)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding=ENCODING, newline="") as stream:
        writer = csv.writer(stream, lineterminator=LINE_TERMINATOR)
        writer.writerow(HEADER)
        writer.writerows(dump_rows(memory, first, last))
