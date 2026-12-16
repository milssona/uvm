"""Интерфейс командной строки интерпретатора УВМ.

Запуск: python -m uvm.interpreter_cli -i program.bin -d dump.csv -r 0 9
"""

import argparse
import sys
from pathlib import Path

from uvm.dump import check_range, write_dump
from uvm.errors import InterpreterError
from uvm.machine import Machine

EXIT_OK = 0
EXIT_ERROR = 1
AUTO_BASE = 0


def parse_address(text):
    """Переводит запись адреса (десятичную или 0x...) в целое."""
    try:
        return int(text, AUTO_BASE)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            f"неверный адрес: {text}"
        ) from error


def build_arg_parser():
    """Создаёт разбор аргументов командной строки."""
    arg_parser = argparse.ArgumentParser(
        prog="uvm-run",
        description="Интерпретатор учебной виртуальной машины (вариант 11).",
    )
    arg_parser.add_argument(
        "-i", "--input", required=True,
        help="путь к двоичному файлу с программой",
    )
    arg_parser.add_argument(
        "-d", "--dump", required=True,
        help="путь к CSV-файлу для дампа памяти",
    )
    arg_parser.add_argument(
        "-r", "--range", required=True, nargs=2, type=parse_address,
        metavar=("FIRST", "LAST"),
        help="диапазон адресов дампа (включительно)",
    )
    return arg_parser


def run(args):
    """Выполняет программу, записывает дамп и печатает отчёт."""
    first, last = args.range
    program = Path(args.input).read_bytes()
    machine = Machine(program)
    check_range(machine.memory, first, last)
    machine.run()
    write_dump(args.dump, machine.memory, first, last)
    print(f"Выполнено команд: {machine.executed}")
    print(f"Дамп памяти {first}..{last} записан в {args.dump}")


def main(argv=None):
    """Точка входа: возвращает код завершения программы."""
    args = build_arg_parser().parse_args(argv)
    try:
        run(args)
    except InterpreterError as error:
        print(f"Ошибка выполнения: {error}", file=sys.stderr)
        return EXIT_ERROR
    except OSError as error:
        print(f"Ошибка работы с файлом: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
