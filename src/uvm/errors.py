"""Исключения ассемблера УВМ."""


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
