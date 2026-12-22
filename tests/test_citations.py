from pathlib import Path

import pytest

from tfc.citations import check_citation, document_ranges
from tfc.schema import CitedValue

ROOT = Path(__file__).resolve().parent.parent
LINES = (ROOT / "data/tenants/T01.txt").read_text().split("\n")
CERT = "HUD-50059 Owner's Certification of Compliance"
VERIF = "Verification of Employment"


def cite(text: str | None, document: str | None, line: int | None) -> CitedValue:
    return CitedValue(text=text, document=document, line=line)


@pytest.mark.req("REQ-004")
def test_both_documents_found_with_their_lines() -> None:
    ranges = document_ranges(LINES)
    assert set(ranges) == {CERT, VERIF}
    assert 12 in ranges[CERT] and 22 in ranges[VERIF]


@pytest.mark.req("REQ-004")
def test_value_on_cited_line_passes() -> None:
    assert check_citation(cite("$34,200.00", CERT, 12), LINES).ok


@pytest.mark.req("REQ-004")
def test_short_document_name_is_accepted() -> None:
    assert check_citation(cite("$34,200.00", "HUD-50059", 12), LINES).ok


@pytest.mark.req("REQ-004")
def test_value_not_on_cited_line_fails() -> None:
    result = check_citation(cite("$34,200.00", CERT, 10), LINES)
    assert not result.ok
    assert "not on line 10" in result.reason


@pytest.mark.req("REQ-004")
def test_invented_value_fails() -> None:
    assert not check_citation(cite("$99,999.00", CERT, 12), LINES).ok


@pytest.mark.req("REQ-004")
def test_line_in_the_other_document_fails() -> None:
    # Line 22 holds the same amount, but it's in the verification, not the certification.
    result = check_citation(cite("$34,200.00", CERT, 22), LINES)
    assert not result.ok
    assert "not inside" in result.reason


@pytest.mark.req("REQ-004")
def test_unknown_document_fails() -> None:
    assert not check_citation(cite("$34,200.00", "Bank statement", 12), LINES).ok


@pytest.mark.req("REQ-004")
def test_line_outside_the_file_fails() -> None:
    assert not check_citation(cite("$34,200.00", CERT, 999), LINES).ok
    assert not check_citation(cite("$34,200.00", CERT, None), LINES).ok


@pytest.mark.req("REQ-004")
def test_no_value_claimed_passes_with_reason() -> None:
    result = check_citation(cite(None, None, None), LINES)
    assert result.ok
    assert result.reason == "no value claimed"
