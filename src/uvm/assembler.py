"""Трансляция операторов ассемблера во внутреннее представление."""

from uvm.errors import AssemblerError
from uvm.instruction import Instruction
from uvm.isa import COMMANDS_BY_KIND, OPCODE_FIELD_NAME
from uvm.parser import parse

MIN_OPERAND = 0


def check_range(spec, statement):
    """Проверяет, что операнд помещается в поле B команды."""
    limit = spec.operand.max_value
    if not MIN_OPERAND <= statement.operand <= limit:
        raise AssemblerError(
            f"Значение {statement.operand} вне диапазона "
            f"{MIN_OPERAND}..{limit} для поля {spec.operand.name}",
            statement.line,
        )


def translate(statement):
    """Переводит оператор в команду (мнемоника и значения полей)."""
    spec = COMMANDS_BY_KIND[statement.kind]
    check_range(spec, statement)
    fields = {
        OPCODE_FIELD_NAME: spec.opcode,
        spec.operand.name: statement.operand,
    }
    return Instruction(spec.mnemonic, fields)


def assemble(text):
    """Переводит текст программы во внутреннее представление."""
    return [translate(statement) for statement in parse(text)]
