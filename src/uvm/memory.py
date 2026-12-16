"""Модель памяти УВМ.

Память команд и память данных объединены: это один массив ячеек.
Адресное пространство задаётся шириной поля адреса команд чтения
из памяти (16 бит). Программа загружается с адреса 0, по одному байту
в ячейку; ячейка данных хранит одно целое число.
"""

from uvm.errors import InterpreterError
from uvm.isa import COMMANDS_BY_KIND, KIND_READ_MEMORY

ADDRESS_WIDTH = COMMANDS_BY_KIND[KIND_READ_MEMORY].operand.width
MEMORY_SIZE = 1 << ADDRESS_WIDTH
MIN_ADDRESS = 0
INITIAL_VALUE = 0


class Memory:
    """Единая память команд и данных."""

    def __init__(self, size=MEMORY_SIZE):
        """Создаёт память из size ячеек, заполненных нулями."""
        self.cells = [INITIAL_VALUE] * size

    @property
    def size(self):
        """Число ячеек памяти."""
        return len(self.cells)

    def check_address(self, address):
        """Проверяет, что адрес попадает в память."""
        if not MIN_ADDRESS <= address < self.size:
            raise InterpreterError(
                f"Адрес {address} вне памяти {MIN_ADDRESS}..{self.size - 1}"
            )

    def read(self, address):
        """Возвращает значение ячейки."""
        self.check_address(address)
        return self.cells[address]

    def write(self, address, value):
        """Записывает значение в ячейку."""
        self.check_address(address)
        self.cells[address] = value

    def load(self, data, start=MIN_ADDRESS):
        """Копирует байты data в память, начиная с адреса start."""
        self.check_address(start)
        end = start + len(data)
        if end > self.size:
            raise InterpreterError(
                f"Программа в {len(data)} байт не помещается в память"
            )
        self.cells[start:end] = list(data)
