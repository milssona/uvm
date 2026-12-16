"""Внутреннее представление команды УВМ."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Instruction:
    """Команда: мнемоника и значения полей (имя поля -> значение)."""

    mnemonic: str
    fields: dict = field(default_factory=dict)


def format_fields(instruction):
    """Возвращает поля в формате тестов спецификации: A=44, B=973."""
    return ", ".join(
        f"{name}={value}" for name, value in instruction.fields.items()
    )
