"""Сквозные тесты командной строки интерпретатора."""

import csv
from pathlib import Path

import pytest

from helpers import ARGPARSE_ERROR_CODE, build, exit_code, launch_module
from uvm.interpreter_cli import EXIT_ERROR, EXIT_OK, main

PROGRAM = "push(200); push(11); mem[pop()] = pop();"
ROWS = [["address", "value"], ["200", "11"], ["201", "0"]]
EXECUTED_LINE = "Выполнено команд: 3"


def prepare(tmp_path, source=PROGRAM):
    """Записывает двоичную программу и возвращает пути файлов."""
    binary = tmp_path / "program.bin"
    binary.write_bytes(build(source))
    return str(binary), str(tmp_path / "dump.csv")


def read_rows(path):
    """Читает CSV-файл в список строк."""
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.reader(stream))


def test_run_writes_dump(tmp_path, capsys):
    """Программа выполняется, дамп записывается, выводится отчёт."""
    binary, dump = prepare(tmp_path)
    args = ["-i", binary, "-d", dump, "-r", "200", "201"]
    assert main(args) == EXIT_OK
    assert read_rows(dump) == ROWS
    out = capsys.readouterr().out.splitlines()
    assert EXECUTED_LINE in out


def test_hex_range(tmp_path):
    """Адреса диапазона можно задавать в шестнадцатеричном виде."""
    binary, dump = prepare(tmp_path)
    assert main(["-i", binary, "-d", dump, "-r", "0xC8", "0xC9"]) == EXIT_OK
    assert read_rows(dump) == ROWS


def test_bad_address_argument(tmp_path):
    """Нечисловой адрес отклоняется разбором аргументов."""
    binary, dump = prepare(tmp_path)
    args = ["-i", binary, "-d", dump, "-r", "abc", "1"]
    assert exit_code(main, args) == ARGPARSE_ERROR_CODE


def test_range_error_before_run(tmp_path, capsys):
    """Неверный диапазон - ошибка, дамп не создаётся."""
    binary, dump = prepare(tmp_path)
    assert main(["-i", binary, "-d", dump, "-r", "5", "1"]) == EXIT_ERROR
    assert "Ошибка выполнения" in capsys.readouterr().err
    assert not Path(dump).exists()


def test_runtime_error(tmp_path, capsys):
    """Ошибка выполнения: код 1 и сообщение в stderr."""
    binary, dump = prepare(tmp_path, "mem[pop()] = pop();")
    assert main(["-i", binary, "-d", dump, "-r", "0", "1"]) == EXIT_ERROR
    assert "Стек пуст" in capsys.readouterr().err


def test_missing_binary(tmp_path, capsys):
    """Несуществующий двоичный файл - понятная ошибка."""
    args = ["-i", str(tmp_path / "no.bin"), "-d", str(tmp_path / "d.csv"),
            "-r", "0", "1"]
    assert main(args) == EXIT_ERROR
    assert "Ошибка работы с файлом" in capsys.readouterr().err


@pytest.mark.parametrize("args", [
    [], ["-i", "a.bin"], ["-i", "a.bin", "-d", "d.csv"],
    ["-i", "a.bin", "-d", "d.csv", "-r", "1"],
])
def test_missing_arguments(args):
    """Без обязательных ключей argparse завершает работу с кодом 2."""
    assert exit_code(main, args) == ARGPARSE_ERROR_CODE


def test_module_launch(tmp_path):
    """Запуск как python -m uvm.interpreter_cli работает."""
    binary, dump = prepare(tmp_path)
    args = ["-i", binary, "-d", dump, "-r", "200", "201"]
    result = launch_module("uvm.interpreter_cli", args)
    assert result.returncode == EXIT_OK
    assert read_rows(dump) == ROWS
