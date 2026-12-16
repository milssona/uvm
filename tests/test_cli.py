"""Сквозные тесты командной строки ассемблера."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from spec_data import (
    SPEC_BINARY,
    SPEC_BYTE_LINES,
    SPEC_PROGRAM,
    SPEC_SIZE_LINE,
)
from uvm.assembler_cli import EXIT_ERROR, EXIT_OK, main

ARGPARSE_ERROR_CODE = 2
SRC_DIR = Path(__file__).resolve().parent.parent / "src"
LOAD_CONST_SIZE_LINE = "Размер двоичного файла: 4 байт"


def write_source(tmp_path, text):
    """Записывает исходный текст и возвращает пути входа и выхода."""
    source = tmp_path / "program.uvm"
    source.write_text(text, encoding="utf-8")
    return str(source), str(tmp_path / "program.bin")


def test_test_mode_prints_bytes(tmp_path, capsys):
    """В режиме тестирования выводятся байты команд и размер файла."""
    source, output = write_source(tmp_path, SPEC_PROGRAM)
    assert main(["-i", source, "-o", output, "--test"]) == EXIT_OK
    expected = SPEC_BYTE_LINES + [SPEC_SIZE_LINE]
    assert capsys.readouterr().out.splitlines() == expected


def test_short_test_flag(tmp_path, capsys):
    """Ключ -t равнозначен --test."""
    source, output = write_source(tmp_path, "push(973);")
    assert main(["-i", source, "-o", output, "-t"]) == EXIT_OK
    expected = [SPEC_BYTE_LINES[0], LOAD_CONST_SIZE_LINE]
    assert capsys.readouterr().out.splitlines() == expected


def test_normal_mode_prints_only_size(tmp_path, capsys):
    """Без режима тестирования выводится только размер файла."""
    source, output = write_source(tmp_path, SPEC_PROGRAM)
    assert main(["-i", source, "-o", output]) == EXIT_OK
    assert capsys.readouterr().out.splitlines() == [SPEC_SIZE_LINE]


def test_binary_file_is_written(tmp_path):
    """Двоичный файл содержит машинный код программы."""
    source, output = write_source(tmp_path, SPEC_PROGRAM)
    assert main(["-i", source, "-o", output]) == EXIT_OK
    assert Path(output).read_bytes() == SPEC_BINARY


def test_output_directory_is_created(tmp_path):
    """Недостающие каталоги пути результата создаются."""
    source, _ = write_source(tmp_path, SPEC_PROGRAM)
    output = tmp_path / "out" / "nested" / "program.bin"
    assert main(["-i", source, "-o", str(output)]) == EXIT_OK
    assert output.read_bytes() == SPEC_BINARY


def test_empty_program(tmp_path, capsys):
    """Пустая программа даёт пустой файл нулевого размера."""
    source, output = write_source(tmp_path, "// пусто\n")
    assert main(["-i", source, "-o", output]) == EXIT_OK
    assert Path(output).read_bytes() == b""
    assert "Размер двоичного файла: 0 байт" in capsys.readouterr().out


def test_syntax_error(tmp_path, capsys):
    """Ошибка в тексте: код 1, сообщение в stderr с номером строки."""
    source, output = write_source(tmp_path, "push(1);\nbad;")
    assert main(["-i", source, "-o", output]) == EXIT_ERROR
    captured = capsys.readouterr()
    assert "строка 2" in captured.err
    assert not captured.out


def test_no_output_file_on_error(tmp_path):
    """При ошибке трансляции двоичный файл не создаётся."""
    source, output = write_source(tmp_path, "push(2097152);")
    assert main(["-i", source, "-o", output]) == EXIT_ERROR
    assert not Path(output).exists()


def test_range_error(tmp_path, capsys):
    """Значение вне диапазона - ошибка трансляции."""
    source, output = write_source(tmp_path, "push(2097152);")
    assert main(["-i", source, "-o", output]) == EXIT_ERROR
    assert "вне диапазона" in capsys.readouterr().err


def test_missing_input_file(tmp_path, capsys):
    """Несуществующий входной файл - понятная ошибка."""
    args = ["-i", str(tmp_path / "no.uvm"), "-o", str(tmp_path / "o.bin")]
    assert main(args) == EXIT_ERROR
    assert "Ошибка работы с файлом" in capsys.readouterr().err


def test_output_path_is_directory(tmp_path, capsys):
    """Если результат нельзя записать, выводится ошибка, а не трассировка."""
    source, _ = write_source(tmp_path, SPEC_PROGRAM)
    assert main(["-i", source, "-o", str(tmp_path)]) == EXIT_ERROR
    assert "Ошибка работы с файлом" in capsys.readouterr().err


def test_not_utf8_input(tmp_path, capsys):
    """Файл не в кодировке UTF-8 - ошибка чтения, а не падение."""
    source = tmp_path / "broken.uvm"
    source.write_bytes(b"\xff\xfe\xfa")
    args = ["-i", str(source), "-o", str(tmp_path / "o.bin")]
    assert main(args) == EXIT_ERROR
    assert "Ошибка работы с файлом" in capsys.readouterr().err


@pytest.mark.parametrize("args", [[], ["-i", "a.uvm"], ["-o", "a.bin"]])
def test_missing_arguments(args):
    """Без обязательных ключей argparse завершает работу с кодом 2."""
    with pytest.raises(SystemExit) as info:
        main(args)
    assert info.value.code == ARGPARSE_ERROR_CODE


def test_module_launch(tmp_path):
    """Запуск как python -m uvm работает."""
    source, output = write_source(tmp_path, SPEC_PROGRAM)
    env = {**os.environ, "PYTHONPATH": str(SRC_DIR),
           "PYTHONIOENCODING": "utf-8"}
    result = subprocess.run(
        [sys.executable, "-m", "uvm", "-i", source, "-o", output, "--test"],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == EXIT_OK
    assert result.stdout.splitlines() == SPEC_BYTE_LINES + [SPEC_SIZE_LINE]
