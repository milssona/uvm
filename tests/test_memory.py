"""Тесты модели памяти."""

import pytest

from uvm.errors import InterpreterError
from uvm.memory import ADDRESS_WIDTH, MEMORY_SIZE, Memory

SMALL_SIZE = 8
LAST_ADDRESS = SMALL_SIZE - 1
VALUE = 42
NEGATIVE_VALUE = -1
PROGRAM = bytes([0xAC, 0xE6, 0x01])
START = 3
ZERO = 0
SPACE_SIZE = (16, 65536)


def test_address_space_matches_address_field():
    """Размер памяти определяется 16-битным полем адреса."""
    assert (ADDRESS_WIDTH, MEMORY_SIZE) == SPACE_SIZE


def test_memory_is_zero_filled():
    """Новая память заполнена нулями."""
    memory = Memory(SMALL_SIZE)
    assert memory.cells == [ZERO] * SMALL_SIZE


def test_write_and_read():
    """Записанное значение читается обратно, в том числе отрицательное."""
    memory = Memory(SMALL_SIZE)
    memory.write(LAST_ADDRESS, VALUE)
    memory.write(ZERO, NEGATIVE_VALUE)
    actual = [memory.read(LAST_ADDRESS), memory.read(ZERO)]
    assert actual == [VALUE, NEGATIVE_VALUE]


def test_load_program_at_start():
    """Программа загружается с адреса 0 по байту в ячейку."""
    memory = Memory(SMALL_SIZE)
    memory.load(PROGRAM)
    assert memory.cells[:len(PROGRAM)] == list(PROGRAM)


def test_load_program_at_address():
    """Программу можно загрузить с произвольного адреса."""
    memory = Memory(SMALL_SIZE)
    memory.load(PROGRAM, START)
    assert memory.cells[START:START + len(PROGRAM)] == list(PROGRAM)


@pytest.mark.parametrize("address", [-1, SMALL_SIZE, MEMORY_SIZE])
def test_address_out_of_range(address):
    """Чтение и запись за пределами памяти - ошибка."""
    memory = Memory(SMALL_SIZE)
    with pytest.raises(InterpreterError, match="вне памяти"):
        memory.read(address)
    with pytest.raises(InterpreterError, match="вне памяти"):
        memory.write(address, VALUE)


def test_program_too_large():
    """Слишком большая программа не помещается в память."""
    memory = Memory(SMALL_SIZE)
    with pytest.raises(InterpreterError, match="не помещается"):
        memory.load(bytes(SMALL_SIZE + 1))


def test_error_describe():
    """Сообщение об ошибке содержит адрес команды, если он известен."""
    assert str(InterpreterError("сбой", START)) == (
        "сбой (команда по адресу 3)")
    assert str(InterpreterError("сбой")) == "сбой"
