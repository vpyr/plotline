from decimal import Decimal

import pytest

from remarket.normalize import parse_number


@pytest.mark.parametrize("text,expected", [
    ("R$ 450.000", Decimal("450000")),
    ("450,000", Decimal("450000")),
    ("85 m²", Decimal("85")),
    ("1.250.000", Decimal("1250000")),
    ("75,5", Decimal("75.5")),
    (None, None),
    ("n/a", None),
])
def test_parse_number(text, expected):
    assert parse_number(text) == expected
