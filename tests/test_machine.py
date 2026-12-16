"""Тесты интерпретатора: загрузка константы, чтение и запись памяти."""

import pytest

from helpers import build, run_program
from uvm.errors import AssemblerError, InterpreterError
from uvm.machine import Machine

ZERO = 0
LOAD_RESULT = [973]
THREE_PUSHES = [1, 2, 3]
ZERO_STACK = [0]
EMPTY_RUN = (0, [])
ADDRESS = 400
VALUE = 7
OFFSET = 5
MAX_CONST = 2097151
BIG_ADDRESS = 70000


def test_load_const_pushes_constant():
    """Загрузка константы кладёт её на стек."""
    machine = run_program("push(973);")
    assert machine.stack == LOAD_RESULT


def test_stack_order():
    """Новые элементы ложатся поверх предыдущих."""
    machine = run_program("push(1); push(2); push(3);")
    assert machine.stack == THREE_PUSHES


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
    stack = run_program(f"push(mem[{ADDRESS}]);").stack
    assert stack == ZERO_STACK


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
    assert (machine.executed, machine.stack) == EMPTY_RUN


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


NEGATIVE_VALUE = -5
NEGATIVE_ONE = -1
SOURCE_ADDRESS = 500
SGN_CASES = [(VALUE, [1]), (0, [0]), (NEGATIVE_VALUE, [-1])]


@pytest.mark.parametrize("value, expected", SGN_CASES)
def test_sgn_command(value, expected):
    """Команда sgn() кладёт на стек знак значения из памяти."""
    machine = Machine(build(f"push(sgn(mem[{ADDRESS}]));"))
    machine.memory.write(ADDRESS, value)
    machine.run()
    assert machine.stack == expected


def test_sgn_of_untouched_memory():
    """Знак нетронутой ячейки равен нулю."""
    stack = run_program(f"push(sgn(mem[{ADDRESS}]));").stack
    assert stack == ZERO_STACK


def test_sgn_does_not_change_memory():
    """Команда sgn() только читает память."""
    machine = Machine(build(f"push(sgn(mem[{ADDRESS}]));"))
    machine.memory.write(ADDRESS, VALUE)
    machine.run()
    assert machine.memory.read(ADDRESS) == VALUE


def test_sgn_result_is_stored():
    """Результат sgn() можно записать в память."""
    source = (f"push({ADDRESS}); push(sgn(mem[{SOURCE_ADDRESS}]));"
              f"mem[pop()] = pop();")
    machine = Machine(build(source))
    machine.memory.write(SOURCE_ADDRESS, NEGATIVE_VALUE)
    machine.run()
    assert machine.memory.read(ADDRESS) == NEGATIVE_ONE


def test_sgn_outside_memory_is_impossible_to_encode():
    """Адрес больше 16 бит не ассемблируется, а не портит память."""
    with pytest.raises(AssemblerError, match="вне диапазона"):
        build(f"push(sgn(mem[{BIG_ADDRESS}]));")
