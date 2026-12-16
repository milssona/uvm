"""Интерфейс командной строки ассемблера УВМ."""

import argparse
import sys
from pathlib import Path

from uvm.assembler import assemble
from uvm.encoder import encode, encode_program, format_bytes
from uvm.errors import AssemblerError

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
        help="режим тестирования: вывести байты каждой команды",
    )
    return arg_parser


def report_lines(program, code, test_mode):
    """Возвращает строки для вывода на экран."""
    lines = []
    if test_mode:
        lines.extend(format_bytes(encode(item)) for item in program)
    lines.append(f"Размер двоичного файла: {len(code)} байт")
    return lines


def write_binary(path, code):
    """Записывает машинный код в файл, создавая каталоги пути."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(code)


def run(args):
    """Ассемблирует файл, записывает результат и печатает отчёт."""
    text = Path(args.input).read_text(encoding=ENCODING)
    program = assemble(text)
    code = encode_program(program)
    write_binary(args.output, code)
    for line in report_lines(program, code, args.test):
        print(line)


def main(argv=None):
    """Точка входа: возвращает код завершения программы."""
    args = build_arg_parser().parse_args(argv)
    try:
        run(args)
    except AssemblerError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    except (OSError, UnicodeDecodeError) as error:
        print(f"Ошибка работы с файлом: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK
