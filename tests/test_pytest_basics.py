import pytest


def add(a, b):
    return a + b


def test_add_basic():
    assert add(2, 3) == 5
    assert add(-1, 1) == 0


def test_exceptions():
    with pytest.raises(ZeroDivisionError):
        _ = 10 / 0


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (1, 2, 3),
        (5, 5, 10),
        (-2, 4, 2),
        (0, 0, 0),
    ],
)
def test_add_parametrized(a, b, expected):
    assert add(a, b) == expected
