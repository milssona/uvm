"""Арифметико-логическое устройство (АЛУ) УВМ."""

ZERO = 0
POSITIVE = 1
NEGATIVE = -1


def sgn(value):
    """Возвращает знак числа: 1 для положительного, -1 для
    отрицательного и 0 для нуля.
    """
    if value > ZERO:
        return POSITIVE
    if value < ZERO:
        return NEGATIVE
    return ZERO
