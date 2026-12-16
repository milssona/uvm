"""Вспомогательные функции для тестов интерпретатора."""

import os
import subprocess
import sys
from pathlib import Path

from uvm.assembler import assemble
from uvm.encoder import encode_program
from uvm.machine import Machine


def build(source):
    """Ассемблирует текст программы в машинный код."""
    return encode_program(assemble(source))


def run_program(source):
    """Выполняет программу на новой машине и возвращает машину."""
    machine = Machine(build(source))
    machine.run()
    return machine


SRC_DIR = Path(__file__).resolve().parent.parent / "src"
ARGPARSE_ERROR_CODE = 2


def launch_module(module, args):
    """Запускает python -m module с аргументами и возвращает результат."""
    env = {**os.environ, "PYTHONPATH": str(SRC_DIR),
           "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [sys.executable, "-m", module, *args],
        env=env, capture_output=True, text=True, encoding="utf-8",
        check=False,
    )


def exit_code(main, args):
    """Возвращает код выхода, с которым разбор аргументов завершил main."""
    try:
        main(args)
    except SystemExit as stop:
        return stop.code
    return None
