"""REQ-013: the session-end check refuses a stale or empty handoff."""

import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from tfc.session import handoff_problems, next_steps, today

DAY = date(2026, 12, 22)
GOOD = """# Handoff
Last updated: 2026-12-22 (end of session)

## Next session
1. Do the thing.
2. Then the other.

## Session record
- stuff
"""


@pytest.mark.req("REQ-013")
def test_current_handoff_passes() -> None:
    assert handoff_problems(GOOD, DAY) == []


@pytest.mark.req("REQ-013")
def test_stale_date_fails() -> None:
    assert handoff_problems(GOOD, date(2026, 12, 23)) == [
        "last updated 2026-12-22, not today (2026-12-23)"
    ]


@pytest.mark.req("REQ-013")
def test_missing_date_fails() -> None:
    assert "no 'Last updated: YYYY-MM-DD' line" in handoff_problems(
        GOOD.replace("Last updated", "Updated"), DAY
    )


@pytest.mark.req("REQ-013")
def test_missing_next_section_fails() -> None:
    assert "no '## Next session' section" in handoff_problems(
        GOOD.replace("## Next session", "## Later"), DAY
    )


@pytest.mark.req("REQ-013")
def test_next_section_without_steps_fails() -> None:
    text = GOOD.replace("1. Do the thing.\n2. Then the other.\n", "TBD\n")
    assert handoff_problems(text, DAY) == ["the next-session section has no numbered steps"]


@pytest.mark.req("REQ-013")
def test_steps_in_a_later_section_do_not_count() -> None:
    text = GOOD.replace("1. Do the thing.\n2. Then the other.\n", "TBD\n") + "1. old step\n"
    assert handoff_problems(text, DAY) == ["the next-session section has no numbered steps"]


@pytest.mark.req("REQ-013")
def test_next_steps_stops_at_the_next_heading() -> None:
    section = next_steps(GOOD)
    assert section.startswith("## Next session")
    assert "2. Then the other." in section
    assert "Session record" not in section


@pytest.mark.req("REQ-013")
@pytest.mark.parametrize(("stamp", "code"), [("today", 0), ("2000-01-01", 1)])
def test_check_command_exit_code(tmp_path: Path, stamp: str, code: int) -> None:
    day = today().isoformat() if stamp == "today" else stamp
    handoff = tmp_path / "HANDOFF.md"
    handoff.write_text(GOOD.replace("2026-12-22", day))
    cmd = [sys.executable, "-m", "tfc.session", "check", str(handoff)]
    assert subprocess.run(cmd, capture_output=True).returncode == code
