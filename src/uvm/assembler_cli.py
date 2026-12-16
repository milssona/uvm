"""Интерфейс командной строки ассемблера УВМ."""

import argparse
import sys
from pathlib import Path

from uvm.assembler import assemble
from uvm.errors import AssemblerError
from uvm.instruction import format_fields

EXIT_OK = 0
EXIT_ERROR = 1
ENCODING = "utf-8"


def build_arg_parser():
    """Создаёт разбор аргументов командной строки."""
    arg_parser = argparse.ArgumentParser(
        prog="uvm",
        description="Ассемблер учебной виртуальной машины (вариант 11).",
    )
    arg_parser.add_argument(
        "-i", "--input", required=True,
        help="путь к исходному файлу с текстом программы",
    )
    arg_parser.add_argument(
        "-o", "--output", required=True,
        help="путь к двоичному файлу-результату",
    )
    arg_parser.add_argument(
        "-t", "--test", action="store_true",
        help="режим тестирования: вывести поля и значения команд",
    )
    return arg_parser


def report_lines(program, test_mode):
    """Возвращает строки для вывода на экран."""
    if test_mode:
        return [format_fields(instruction) for instruction in program]
    return [f"Ассемблировано команд: {len(program)}"]


def main(argv=None):
    """Точка входа: возвращает код завершения программы."""
    args = build_arg_parser().parse_args(argv)
    try:
        text = Path(args.input).read_text(encoding=ENCODING)
        program = assemble(text)
    except AssemblerError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    except (OSError, UnicodeDecodeError) as error:
        print(f"Ошибка чтения файла: {error}", file=sys.stderr)
        return EXIT_ERROR
    for line in report_lines(program, args.test):
        print(line)
    return EXIT_OK
