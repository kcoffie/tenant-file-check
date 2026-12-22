"""REQ-012: the gate ledger's scorecard and headline are computed from its rows."""

import re
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LEDGER = (ROOT / "docs/LEDGER.md").read_text()
OPEN_FOR = {"before commit", "before PR", "on main", "on main (open)"}
CAUGHT, SHOULD, OPEN = 4, 5, 6  # columns after "Found"


def section(name: str) -> list[list[str]]:
    body = LEDGER.split(f"## {name}\n", 1)[1].split("\n## ", 1)[0]
    rows = [line for line in body.splitlines() if line.startswith("| ")]
    # Split on unescaped pipes only, the way GitHub renders the table.
    return [[c.strip() for c in re.split(r"(?<!\\)\|", row)[1:-1]] for row in rows[1:]]


def first_word(cell: str) -> str:
    match = re.match(r"[\w—]+", cell)
    assert match, f"no gate in {cell!r}"
    return match.group(0)


def gates() -> set[str]:
    line = next(line for line in LEDGER.splitlines() if line.startswith("**Gates:**"))
    return set(re.findall(r"`(\w+)`", line))


def first_pr(introduced: str) -> int:
    """The first PR in an "Introduced in" cell; 0 for a commit made before there were PRs."""
    if introduced.endswith("(no PR)"):
        return 0
    match = re.fullmatch(r"#(\d+)(, #\d+)*", introduced)
    assert match, f"name the PR that introduced it, not {introduced!r}"
    return int(match.group(1))


def headline(rows: list[list[str]]) -> str:
    caught = Counter(first_word(r[CAUGHT]) for r in rows)
    should = Counter(first_word(r[SHOULD]) for r in rows)
    escaped = sum(r[OPEN].startswith("on main") for r in rows)
    n = len(rows)
    return (
        f"**Headline:** the reviewer caught {caught['reviewer']} of {n}; {should['test']} of {n} "
        f"should have been caught by a test; {escaped} reached main."
    )


@pytest.mark.req("REQ-012")
def test_every_row_has_seven_cells_a_known_gate_and_open_for() -> None:
    for row in section("Defects"):
        assert len(row) == 7, row
        assert first_word(row[CAUGHT]) in gates(), row
        assert first_word(row[SHOULD]) in gates() | {"—"}, row
        assert row[OPEN] in OPEN_FOR, row


@pytest.mark.req("REQ-012")
def test_scorecard_matches_the_rows() -> None:
    rows = section("Defects")
    caught = Counter(first_word(r[CAUGHT]) for r in rows)
    should = Counter(first_word(r[SHOULD]) for r in rows)
    for gate, n_caught, n_should in section("Scorecard"):
        if gate == "**Escaped to main**":
            assert int(n_caught.strip("*")) == sum(r[OPEN].startswith("on main") for r in rows)
        else:
            assert (int(n_caught), int(n_should)) == (caught[gate], should[gate]), gate


@pytest.mark.req("REQ-012")
def test_headline_in_ledger_and_readme_is_computed() -> None:
    expected = headline(section("Defects"))
    assert expected in LEDGER
    assert expected in " ".join((ROOT / "README.md").read_text().split())


@pytest.mark.req("REQ-012")
def test_escaped_pipes_stay_in_one_cell() -> None:
    row = "| a | `x \\|\\| y` | b |"
    assert [c.strip() for c in re.split(r"(?<!\\)\|", row)[1:-1]] == ["a", "`x \\|\\| y`", "b"]


@pytest.mark.req("REQ-012")
def test_readme_shows_the_same_scorecard() -> None:
    table = LEDGER.split("## Scorecard\n", 1)[1].split("\n\n**Headline", 1)[0].strip()
    assert table in (ROOT / "README.md").read_text()


@pytest.mark.req("REQ-012")
def test_scorecard_lists_every_gate_and_sums_to_the_rows() -> None:
    scorecard = {row[0]: row[1] for row in section("Scorecard")}
    assert "**Escaped to main**" in scorecard
    counts = {g: int(n) for g, n in scorecard.items() if g != "**Escaped to main**"}
    assert set(counts) == gates()
    assert sum(counts.values()) == len(section("Defects"))


@pytest.mark.req("REQ-012")
def test_reviews_table_accounts_for_every_reviewer_row() -> None:
    reviews = section("Reviews")
    findings = sum(int(r[3]) + int(r[4]) for r in reviews)
    reviewer_rows = sum(first_word(r[CAUGHT]) == "reviewer" for r in section("Defects"))
    assert findings == reviewer_rows


@pytest.mark.req("REQ-012")
def test_prose_numbers_match_the_rows() -> None:
    rows = section("Defects")
    should = Counter(first_word(r[SHOULD]) for r in rows)
    readme = " ".join((ROOT / "README.md").read_text().split())
    for text in (" ".join(LEDGER.split()), readme):
        assert f"About half the findings ({should['build']} of {len(rows)})" in text
        assert f"Tests missed {should['test']} they" in text


@pytest.mark.req("REQ-012")
def test_open_for_agrees_with_introduced_and_fixed() -> None:
    # Fixed on a later branch than the one that introduced it = it was on main in between.
    for row in section("Defects"):
        introduced, fixed, open_for = row[1], row[2], row[OPEN]
        if open_for == "before PR":
            assert introduced == fixed, row
        elif open_for.startswith("on main"):
            assert introduced != fixed, row


@pytest.mark.req("REQ-012")
def test_escapes_before_and_after_the_review_gate_are_computed() -> None:
    escaped = [r for r in section("Defects") if r[OPEN].startswith("on main")]
    late = sum(first_pr(r[1]) >= 13 for r in escaped)  # #13 added REQ-011
    expected = (
        f"Of the {len(escaped)} escapes to main, {len(escaped) - late} were introduced before "
        f"CI required a recorded review (REQ-011, #13) and {late} in #13 or later"
    )
    for text in (LEDGER, (ROOT / "README.md").read_text()):
        assert expected in " ".join(text.split())


@pytest.mark.req("REQ-012")
def test_an_escape_names_the_pr_that_introduced_it() -> None:
    assert first_pr("#10, #11, #12") == 10
    assert first_pr("f7c324f (no PR)") == 0
    for not_a_pr in ("#8 branch", "docs/handoff-end-of-session-2"):
        with pytest.raises(AssertionError):
            first_pr(not_a_pr)
