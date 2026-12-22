"""The whole pipeline on the fake model, including the eval gate."""

import json
from pathlib import Path

import pytest

from tfc.evaluate import load_expected, score
from tfc.model import FakeModel
from tfc.pipeline import check_file
from tfc.results import FileResult, Results
from tfc.schema import CitedValue, Extraction

ROOT = Path(__file__).resolve().parent.parent
TENANTS = sorted((ROOT / "data/tenants").glob("*.txt"))
CERT = "HUD-50059 Owner's Certification of Compliance"
VERIF = "Verification of Employment"


@pytest.mark.req("REQ-008")
def test_eval_gate_fake_model_matches_the_labels() -> None:
    results = [check_file(p, FakeModel()) for p in TENANTS]
    s = score(results, load_expected(ROOT / "data/expected.json"))
    assert s.mismatches == []
    assert (s.caught, s.planted, s.false_alarms) == (2, 2, 0)


@pytest.mark.req("REQ-008")
def test_eval_counts_a_false_alarm() -> None:
    # Reviewer finding 4: flagging a clean file must show up as a false alarm.
    results = [check_file(p, FakeModel()) for p in TENANTS]
    expected = load_expected(ROOT / "data/expected.json")
    clean = next(r for r in results if r.id == "T01")
    clean.rules[0].status = "Not met"
    s = score(results, expected)
    assert s.false_alarms == 1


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


def _t01(**overrides: CitedValue) -> Extraction:
    good = {
        "certified_income": CitedValue(text="$34,200.00", document=CERT, line=12),
        "verified_income": CitedValue(text="$34,200.00", document=VERIF, line=22),
        "effective_date": CitedValue(text="01/01/2027", document=CERT, line=10),
        "signature_date": CitedValue(text="12/10/2026", document=CERT, line=15),
    }
    return Extraction(**(good | overrides))


def _rule(result: FileResult, name: str) -> str:
    return next(r.status for r in result.rules if r.rule == name)


T01 = ROOT / "data/tenants/T01.txt"


# Reviewer findings 1 and 3: the attacks the reviewer ran, each must end in Needs review.
@pytest.mark.req("REQ-004")
def test_t02_verified_income_borrowed_from_the_certification_is_not_met() -> None:
    canned = Extraction(
        certified_income=CitedValue(text="$31,200.00", document=CERT, line=12),
        verified_income=CitedValue(text="$31,200.00", document=CERT, line=12),
        effective_date=CitedValue(text="01/01/2027", document=CERT, line=10),
        signature_date=CitedValue(text="12/08/2026", document=CERT, line=15),
    )
    result = check_file(ROOT / "data/tenants/T02.txt", FakeModel(canned))
    assert _rule(result, "income_matches") == "Needs review"
    assert result.overall != "Met"


@pytest.mark.req("REQ-004")
def test_t04_blank_signature_filled_from_the_effective_date_is_not_met() -> None:
    canned = Extraction(
        certified_income=CitedValue(text="$45,900.00", document=CERT, line=12),
        verified_income=CitedValue(text="$45,900.00", document=VERIF, line=22),
        effective_date=CitedValue(text="01/01/2027", document=CERT, line=10),
        signature_date=CitedValue(text="01/01/2027", document=CERT, line=10),
    )
    result = check_file(ROOT / "data/tenants/T04.txt", FakeModel(canned))
    assert _rule(result, "signature_on_time") == "Needs review"


@pytest.mark.req("REQ-004")
def test_bad_signature_citation_is_needs_review() -> None:
    result = check_file(
        T01, FakeModel(_t01(signature_date=CitedValue(text="12/10/2026", document=CERT, line=14)))
    )
    assert _rule(result, "signature_on_time") == "Needs review"


@pytest.mark.req("REQ-004")
def test_bad_effective_date_citation_is_needs_review() -> None:
    result = check_file(
        T01, FakeModel(_t01(effective_date=CitedValue(text="01/01/2027", document=CERT, line=11)))
    )
    assert _rule(result, "signature_on_time") == "Needs review"


@pytest.mark.req("REQ-004")
def test_failed_citation_shows_no_source_line() -> None:
    result = check_file(
        T01, FakeModel(_t01(certified_income=CitedValue(text="$34,200.00", document=CERT, line=10)))
    )
    assert result.fields["certified_income"].source_line is None


@pytest.mark.req("REQ-006")
def test_unreadable_signature_date_is_needs_review_not_missing() -> None:
    lines = T01.read_text().split("\n")
    lines[14] = "Date signed: Dec 10th"
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "T01.txt"
        path.write_text("\n".join(lines))
        result = check_file(path, FakeModel())
    assert _rule(result, "signature_on_time") == "Needs review"
    assert "not a date" in next(r.reason for r in result.rules if r.rule == "signature_on_time")


@pytest.mark.req("REQ-007")
def test_not_met_outranks_needs_review_overall() -> None:
    # Income fails its citation (Needs review) while the signature is late (Not met).
    lines = T01.read_text().split("\n")
    lines[14] = "Date signed: 02/01/2027"
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "T01.txt"
        path.write_text("\n".join(lines))
        canned = _t01(
            certified_income=CitedValue(text="$34,200.00", document=CERT, line=10),
            signature_date=CitedValue(text="02/01/2027", document=CERT, line=15),
        )
        result = check_file(path, FakeModel(canned))
    assert _rule(result, "income_matches") == "Needs review"
    assert _rule(result, "signature_on_time") == "Not met"
    assert result.overall == "Not met"


@pytest.mark.req("REQ-009")
def test_published_real_run_matches_the_results_format() -> None:
    Results.model_validate(json.loads((ROOT / "docs/results.json").read_text()))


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
