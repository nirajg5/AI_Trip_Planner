import pytest

from utils.expense_calculator import Calculator


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [(0, 10, 0), (-3, 4, -12), (-3, -4, 12), (10**12, 10**6, 10**18)],
)
def test_multiply_boundaries(left, right, expected):
    assert Calculator.multiply(left, right) == expected


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ((), 0),
        ((0, 0), 0),
        ((10, -4, 2.5), 8.5),
        ((-1.5, -2.5), -4),
    ],
)
def test_calculate_total(values, expected):
    assert Calculator.calculate_total(*values) == expected


@pytest.mark.parametrize(
    ("total", "days", "expected"),
    [(250, 5, 50), (0, 5, 0), (-20, 4, -5), (250, 0, 0), (250, -3, 0)],
)
def test_calculate_daily_budget(total, days, expected):
    assert Calculator.calculate_daily_budget(total, days) == expected
