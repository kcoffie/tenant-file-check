"""Score a run against the labels in data/expected.json."""

import json
from dataclasses import dataclass
from pathlib import Path

from tfc.results import FileResult


@dataclass(frozen=True)
class Score:
    planted: int  # rule results labelled "Not met"
    caught: int  # of those, how many the run also called "Not met"
    false_alarms: int  # labelled "Met" but the run said anything else
    mismatches: list[str]  # "T02 income_matches: expected Not met, got Met"


def load_expected(path: Path) -> dict[str, dict[str, str]]:
    data: dict[str, dict[str, str]] = json.loads(path.read_text())
    return {k: v for k, v in data.items() if not k.startswith("_")}


def score(results: list[FileResult], expected: dict[str, dict[str, str]]) -> Score:
    planted = caught = false_alarms = 0
    mismatches = []
    for result in results:
        got = {r.rule: r.status for r in result.rules}
        for rule, want in expected.get(result.id, {}).items():
            have = got.get(rule, "missing")
            if want == "Not met":
                planted += 1
                caught += have == "Not met"
            elif have != want:
                false_alarms += 1
            if have != want:
                mismatches.append(f"{result.id} {rule}: expected {want}, got {have}")
    return Score(planted, caught, false_alarms, mismatches)
