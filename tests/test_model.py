from pathlib import Path

import pytest

from tfc.model import PROMPT_VERSION, FakeModel, cost_usd, number_lines
from tfc.schema import CitedValue, Extraction

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.req("REQ-003")
def test_number_lines_starts_at_one() -> None:
    assert number_lines("a\nb") == "   1 | a\n   2 | b"


@pytest.mark.req("REQ-003")
def test_fake_model_reads_fields_with_citations() -> None:
    text = number_lines((ROOT / "data/tenants/T01.txt").read_text())
    got = FakeModel().extract(text).extraction
    assert got.certified_income == CitedValue(
        text="$34,200.00", document="HUD-50059 Owner's Certification of Compliance", line=12
    )
    assert got.verified_income.line == 22
    assert got.signature_date.text == "12/10/2026"


@pytest.mark.req("REQ-003")
def test_fake_model_returns_null_for_a_blank_field() -> None:
    text = number_lines((ROOT / "data/tenants/T04.txt").read_text())
    assert FakeModel().extract(text).extraction.signature_date.text is None


@pytest.mark.req("REQ-003")
def test_fake_model_can_return_a_canned_answer() -> None:
    blank = CitedValue(text=None, document=None, line=None)
    canned = Extraction(
        certified_income=blank, verified_income=blank, effective_date=blank, signature_date=blank
    )
    assert FakeModel(canned).extract("anything").extraction is canned


@pytest.mark.req("REQ-007")
def test_cost_uses_per_million_prices() -> None:
    assert cost_usd("claude-opus-5-5", 1_000_000, 0) == pytest.approx(4.00)
    assert cost_usd("unknown-model", 1000, 1000) == 0.0


@pytest.mark.req("REQ-003")
def test_prompt_version_is_a_short_hash() -> None:
    assert len(PROMPT_VERSION) == 8
