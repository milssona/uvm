"""Интерпретатор УВМ: стек, единая память и цикл выполнения команд."""

from uvm.alu import sgn
from uvm.decoder import decode
from uvm.errors import InterpreterError
from uvm.isa import OPERAND_FIELD_NAME
from uvm.memory import Memory

START_ADDRESS = 0


class Machine:
    """Стековая машина с единой памятью команд и данных."""

    def __init__(self, program):
        """Загружает программу (байты) в память с адреса 0."""
        self.memory = Memory()
        self.memory.load(program)
        self.code_size = len(program)
        self.stack = []
        self.pc = START_ADDRESS
        self.executed = 0
        self.handlers = {
            "LOAD_CONST": self.load_const,
            "READ_MEMORY": self.read_memory,
            "WRITE_MEMORY": self.write_memory,
            "SGN": self.sign_of_memory,
        }

    def push(self, value):
        """Кладёт значение на вершину стека."""
        self.stack.append(value)

    def pop(self):
        """Снимает значение с вершины стека."""
        if not self.stack:
            raise InterpreterError("Стек пуст")
        return self.stack.pop()

    def load_const(self, operand):
        """Загрузка константы: новый элемент стека равен полю B."""
        self.push(operand)

    def read_memory(self, operand):
        """Чтение из памяти: на стек кладётся значение ячейки B."""
        self.push(self.memory.read(operand))

    def write_memory(self, operand):
        """Запись в память.

        Первым со стека снимается записываемое значение, вторым -
        адрес; к адресу прибавляется смещение (поле B).
        """
        value = self.pop()
        address = self.pop() + operand
        self.memory.write(address, value)

    def sign_of_memory(self, operand):
        """Унарная операция sgn(): на стек кладётся знак ячейки B."""
        self.push(sgn(self.memory.read(operand)))

    def execute(self, start):
        """Читает, декодирует и выполняет одну команду с адреса start."""
        instruction, size = decode(self.memory, start)
        if start + size > self.code_size:
            raise InterpreterError("Команда выходит за конец программы")
        handler = self.handlers.get(instruction.mnemonic)
        if handler is None:
            raise InterpreterError(
                f"Команда {instruction.mnemonic} не реализована"
            )
        self.pc = start + size
        handler(instruction.fields[OPERAND_FIELD_NAME])
        self.executed += 1

    def step(self):
        """Выполняет очередную команду; ошибки дополняются адресом."""
        start = self.pc
        try:
            self.execute(start)
        except InterpreterError as error:
            if error.address is not None:
                raise
            raise InterpreterError(error.message, start) from error

    def run(self):
        """Выполняет программу от начала до конца."""
        while self.pc < self.code_size:
            self.step()
