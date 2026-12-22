"""The whole pipeline on the fake model, including the eval gate."""

import json
from pathlib import Path

import pytest

from tfc.evaluate import load_expected, score
from tfc.model import FakeModel
from tfc.pipeline import check_file
from tfc.results import Results
from tfc.schema import CitedValue, Extraction

ROOT = Path(__file__).resolve().parent.parent
TENANTS = sorted((ROOT / "data/tenants").glob("*.txt"))
CERT = "HUD-50059 Owner's Certification of Compliance"


@pytest.mark.req("REQ-008")
def test_eval_gate_fake_model_matches_the_labels() -> None:
    results = [check_file(p, FakeModel()) for p in TENANTS]
    s = score(results, load_expected(ROOT / "data/expected.json"))
    assert s.mismatches == []
    assert (s.caught, s.planted, s.false_alarms) == (2, 2, 0)


@pytest.mark.req("REQ-004")
def test_a_bad_citation_is_needs_review_never_met() -> None:
    # The model claims the right amount but points at the wrong line.
    canned = Extraction(
        certified_income=CitedValue(text="$34,200.00", document=CERT, line=10),
        verified_income=CitedValue(
            text="$34,200.00", document="Verification of Employment", line=22
        ),
        effective_date=CitedValue(text="01/01/2027", document=CERT, line=10),
        signature_date=CitedValue(text="12/10/2026", document=CERT, line=15),
    )
    result = check_file(ROOT / "data/tenants/T01.txt", FakeModel(canned))
    income = next(r for r in result.rules if r.rule == "income_matches")
    assert income.status == "Needs review"
    assert "citation" in income.reason
    assert result.overall == "Needs review"


@pytest.mark.req("REQ-007")
def test_file_result_has_status_citation_tokens_and_seconds() -> None:
    result = check_file(ROOT / "data/tenants/T02.txt", FakeModel())
    assert result.overall == "Not met"
    assert result.unit == "204"
    assert result.fields["certified_income"].line == 12
    assert result.fields["certified_income"].source_line is not None
    assert result.seconds >= 0 and result.input_tokens >= 0


@pytest.mark.req("REQ-009")
def test_dashboard_sample_data_matches_the_results_format() -> None:
    Results.model_validate(json.loads((ROOT / "docs/sample-results.json").read_text()))


@pytest.mark.req("REQ-009")
def test_pipeline_output_matches_the_results_format() -> None:
    results = [check_file(p, FakeModel()) for p in TENANTS]
    as_json = json.loads(json.dumps([r.model_dump() for r in results]))
    assert len(as_json) == 5
    Results.model_validate({"engagement": _engagement(), "files": as_json})


def _engagement() -> dict[str, object]:
    return {
        "property": "p",
        "scope": "s",
        "source": "test",
        "model": "fake",
        "prompt_version": "x",
        "generated_at": "now",
        "income_tolerance": 50,
    }
