"""Исключения ассемблера и интерпретатора УВМ."""


class AssemblerError(Exception):
    """Ошибка трансляции с необязательным номером строки."""

    def __init__(self, message, line=None):
        """Сохраняет сообщение и номер строки исходного текста."""
        self.message = message
        self.line = line
        super().__init__(self.describe())

    def describe(self):
        """Возвращает сообщение с номером строки, если он известен."""
        if self.line is None:
            return self.message
        return f"{self.message} (строка {self.line})"


class InterpreterError(Exception):
    """Ошибка выполнения программы на УВМ."""

    def __init__(self, message, address=None):
        """Сохраняет сообщение и адрес команды, на которой возникла ошибка."""
        self.message = message
        self.address = address
        super().__init__(self.describe())

    def describe(self):
        """Возвращает сообщение с адресом команды, если он известен."""
        if self.address is None:
            return self.message
        return f"{self.message} (команда по адресу {self.address})"
