"""Тесты интерпретатора: загрузка константы, чтение и запись памяти."""

import pytest

from helpers import build, run_program
from uvm.errors import InterpreterError
from uvm.machine import Machine

ZERO = 0
ADDRESS = 400
VALUE = 7
OFFSET = 5
MAX_CONST = 2097151
BIG_ADDRESS = 70000


def test_load_const_pushes_constant():
    """Загрузка константы кладёт её на стек."""
    machine = run_program("push(973);")
    assert machine.stack == [973]


def test_stack_order():
    """Новые элементы ложатся поверх предыдущих."""
    machine = run_program("push(1); push(2); push(3);")
    assert machine.stack == [1, 2, 3]


def test_max_constant():
    """Наибольшая 21-битная константа загружается без искажений."""
    assert run_program(f"push({MAX_CONST});").stack == [MAX_CONST]


def test_write_memory():
    """Запись: первым снимается значение, вторым - адрес."""
    source = f"push({ADDRESS}); push({VALUE}); mem[pop()] = pop();"
    machine = run_program(source)
    assert machine.memory.read(ADDRESS) == VALUE
    assert not machine.stack


def test_write_memory_with_offset():
    """К адресу прибавляется смещение из поля B."""
    source = f"push({ADDRESS}); push({VALUE}); mem[pop() + {OFFSET}] = pop();"
    machine = run_program(source)
    assert machine.memory.read(ADDRESS + OFFSET) == VALUE
    assert machine.memory.read(ADDRESS) == ZERO


def test_read_memory_pushes_value():
    """Чтение кладёт значение ячейки на стек."""
    source = (f"push({ADDRESS}); push({VALUE}); mem[pop()] = pop();"
              f"push(mem[{ADDRESS}]);")
    assert run_program(source).stack == [VALUE]


def test_read_untouched_memory_is_zero():
    """Нетронутая ячейка данных содержит ноль."""
    assert run_program(f"push(mem[{ADDRESS}]);").stack == [0]


def test_executed_counter():
    """Счётчик считает выполненные команды."""
    machine = run_program("push(1); push(2); push(3);")
    assert machine.executed == len(machine.stack)


def test_program_is_in_unified_memory():
    """Код программы находится в той же памяти, что и данные."""
    code = build("push(973);")
    machine = Machine(code)
    assert machine.memory.cells[:len(code)] == list(code)


def test_empty_program():
    """Пустая программа выполняется без команд."""
    machine = Machine(b"")
    machine.run()
    assert (machine.executed, machine.stack) == (0, [])


def test_pop_from_empty_stack():
    """Запись при пустом стеке - ошибка с адресом команды."""
    machine = Machine(build("mem[pop()] = pop();"))
    with pytest.raises(InterpreterError, match="Стек пуст") as info:
        machine.run()
    assert info.value.address == ZERO


def test_pop_with_single_element():
    """Для записи нужны два элемента стека."""
    machine = Machine(build("push(1); mem[pop()] = pop();"))
    with pytest.raises(InterpreterError, match="Стек пуст"):
        machine.run()


def test_write_outside_memory():
    """Адрес записи за пределами памяти - ошибка."""
    source = f"push({BIG_ADDRESS}); push(1); mem[pop()] = pop();"
    machine = Machine(build(source))
    with pytest.raises(InterpreterError, match="вне памяти"):
        machine.run()


def test_truncated_command():
    """Команда, обрезанная концом программы, - ошибка."""
    machine = Machine(build("push(973);")[:-1])
    with pytest.raises(InterpreterError, match="выходит за конец"):
        machine.run()


def test_unknown_command():
    """Неизвестный код операции - ошибка."""
    machine = Machine(bytes([0x01]))
    with pytest.raises(InterpreterError, match="Неизвестный код"):
        machine.run()


def test_error_keeps_command_address():
    """Ошибка указывает адрес команды, на которой возникла."""
    machine = Machine(build("push(1); mem[pop()] = pop();"))
    with pytest.raises(InterpreterError) as info:
        machine.run()
    assert info.value.address == len(build("push(1);"))
