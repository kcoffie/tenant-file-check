from datetime import date
from decimal import Decimal

from tfc.schema import parse_date, parse_money


def test_parse_money_reads_dollars_and_commas() -> None:
    assert parse_money("$34,200.00") == Decimal("34200.00")


def test_parse_money_rejects_words() -> None:
    assert parse_money("thirty thousand") is None


def test_parse_date_reads_us_format() -> None:
    assert parse_date("01/01/2027") == date(2027, 1, 1)


def test_parse_date_rejects_blank_and_other_formats() -> None:
    assert parse_date("") is None
    assert parse_date("2027-01-01") is None
