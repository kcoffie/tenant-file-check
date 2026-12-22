"""Rule tests, written from the docstrings before the rules were written."""

from datetime import date
from decimal import Decimal

import pytest

from tfc.rules import INCOME_TOLERANCE, Status, income_matches, signature_on_time

BASE = Decimal("30000.00")
EFFECTIVE = date(2027, 1, 1)


@pytest.mark.req("REQ-005")
def test_tolerance_fits_the_eval_files() -> None:
    # T03 is $20 apart and must pass; T02 is $7,200 apart and must fail.
    assert Decimal("20") <= INCOME_TOLERANCE < Decimal("7200")


@pytest.mark.req("REQ-005")
def test_income_equal_is_met() -> None:
    result = income_matches(BASE, BASE)
    assert result.status == Status.MET
    assert result.rule == "income_matches"


@pytest.mark.req("REQ-005")
def test_income_exactly_at_tolerance_is_met() -> None:
    assert income_matches(BASE, BASE + INCOME_TOLERANCE).status == Status.MET


@pytest.mark.req("REQ-005")
def test_income_just_over_tolerance_is_not_met() -> None:
    over = BASE + INCOME_TOLERANCE + Decimal("0.01")
    assert income_matches(BASE, over).status == Status.NOT_MET


@pytest.mark.req("REQ-005")
def test_income_difference_counts_both_directions() -> None:
    over = BASE + INCOME_TOLERANCE + Decimal("0.01")
    assert income_matches(over, BASE).status == Status.NOT_MET


@pytest.mark.req("REQ-005")
def test_income_missing_either_side_needs_review() -> None:
    assert income_matches(None, BASE).status == Status.NEEDS_REVIEW
    assert income_matches(BASE, None).status == Status.NEEDS_REVIEW


@pytest.mark.req("REQ-006")
def test_signature_before_effective_is_met() -> None:
    result = signature_on_time(date(2026, 12, 10), EFFECTIVE)
    assert result.status == Status.MET
    assert result.rule == "signature_on_time"


@pytest.mark.req("REQ-006")
def test_signature_on_effective_date_is_met() -> None:
    assert signature_on_time(EFFECTIVE, EFFECTIVE).status == Status.MET


@pytest.mark.req("REQ-006")
def test_signature_after_effective_is_not_met() -> None:
    assert signature_on_time(date(2027, 1, 2), EFFECTIVE).status == Status.NOT_MET


@pytest.mark.req("REQ-006")
def test_signature_missing_is_not_met() -> None:
    assert signature_on_time(None, EFFECTIVE).status == Status.NOT_MET


@pytest.mark.req("REQ-006")
def test_effective_missing_needs_review() -> None:
    assert signature_on_time(date(2026, 12, 10), None).status == Status.NEEDS_REVIEW


@pytest.mark.req("REQ-005")
def test_every_result_has_a_reason() -> None:
    results = [
        income_matches(BASE, BASE),
        income_matches(None, BASE),
        signature_on_time(None, EFFECTIVE),
        signature_on_time(date(2026, 12, 10), None),
    ]
    assert all(r.reason.strip() for r in results)
