"""REQ-012: the gate ledger's scorecard is computed from its rows, not typed by hand."""

import re
from collections import Counter
from pathlib import Path

import pytest

LEDGER = (Path(__file__).resolve().parents[1] / "docs/LEDGER.md").read_text()


def section(name: str) -> list[list[str]]:
    body = LEDGER.split(f"## {name}\n", 1)[1].split("\n## ", 1)[0]
    rows = [line for line in body.splitlines() if line.startswith("| ")]
    return [[cell.strip() for cell in row.strip("|").split(" | ")] for row in rows[1:]]


def caught_by(rows: list[list[str]]) -> Counter[str]:
    return Counter(re.match(r"\w+", row[3]).group(0) for row in rows)  # type: ignore[union-attr]


@pytest.mark.req("REQ-012")
def test_scorecard_matches_the_defect_rows() -> None:
    defects = section("Defects")
    scorecard = {row[0]: int(row[1].strip("*")) for row in section("Scorecard")}
    escaped = scorecard.pop("**Escaped to main**")
    assert scorecard == dict(caught_by(defects))
    assert escaped == sum(row[5] == "on main" for row in defects)


@pytest.mark.req("REQ-012")
def test_every_row_names_a_known_gate() -> None:
    gates = {"hook", "CI", "test", "mutation", "reviewer", "architect", "build", "owner", "runtime"}
    assert set(caught_by(section("Defects"))) <= gates


@pytest.mark.req("REQ-012")
def test_counter_counts_gates_from_the_first_word() -> None:
    rows = [["d", "r", "w", "reviewer (late)", "s", "o"], ["d", "r", "w", "reviewer", "s", "o"]]
    assert caught_by(rows) == Counter({"reviewer": 2})
