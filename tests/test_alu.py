"""Тесты арифметико-логического устройства."""

import pytest

from uvm.alu import sgn

CASES = [
    (2097151, 1),
    (973, 1),
    (1, 1),
    (0, 0),
    (-1, -1),
    (-973, -1),
    (-2097151, -1),
]


@pytest.mark.parametrize("value, expected", CASES)
def test_sgn(value, expected):
    """sgn() возвращает 1, 0 или -1 по знаку числа."""
    assert sgn(value) == expected


def test_sgn_result_is_idempotent():
    """Повторное применение sgn() не меняет результат."""
    results = [(sgn(sgn(value)), sgn(value)) for value, _ in CASES]
    assert all(first == second for first, second in results)
