import pytest

from ledger.errors import LedgerError
from ledger.money import format_amount, parse_amount


@pytest.mark.parametrize(
    "text, cents",
    [
        ("12.5", 1250),
        ("12.50", 1250),
        ("0.01", 1),
        ("100", 10000),
        (" 8 ", 800),
    ],
)
def test_parse_amount_valid(text, cents):
    assert parse_amount(text) == cents


@pytest.mark.parametrize("text", ["abc", "", "0", "-3", "1.234", "nan", "inf"])
def test_parse_amount_invalid(text):
    with pytest.raises(LedgerError):
        parse_amount(text)


def test_parse_amount_has_no_float_error():
    # 0.1 + 0.2 用浮点数算是 0.30000000000000004，用"分"算正好是 30
    assert parse_amount("0.1") + parse_amount("0.2") == 30


@pytest.mark.parametrize(
    "cents, text",
    [(1250, "12.50"), (1, "0.01"), (10000, "100.00"), (5, "0.05")],
)
def test_format_amount(cents, text):
    assert format_amount(cents) == text