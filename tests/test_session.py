"""REQ-013: the session-end check refuses a stale or empty handoff."""

import os
import subprocess
import sys
from datetime import UTC, date, datetime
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
@pytest.mark.parametrize(("on", "code"), [("2026-12-22", 0), ("2026-12-23", 1)])
def test_check_command_exit_code(tmp_path: Path, on: str, code: int) -> None:
    handoff = tmp_path / "HANDOFF.md"
    handoff.write_text(GOOD)
    cmd = [sys.executable, "-m", "tfc.session", "check", str(handoff)]
    env = os.environ | {"TFC_TODAY": on}
    assert subprocess.run(cmd, capture_output=True, env=env).returncode == code


@pytest.mark.req("REQ-013")
def test_today_is_the_pacific_date(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TFC_TODAY", raising=False)
    # 07:00 UTC on 12-22 is still 23:00 on 12-21 in Pacific time.
    assert today(datetime(2026, 12, 22, 7, 0, tzinfo=UTC)) == date(2026, 12, 21)
    assert today(datetime(2026, 12, 22, 9, 0, tzinfo=UTC)) == date(2026, 12, 22)


@pytest.mark.req("REQ-013")
def test_next_command_prints_the_steps(tmp_path: Path) -> None:
    handoff = tmp_path / "HANDOFF.md"
    handoff.write_text(GOOD)
    cmd = [sys.executable, "-m", "tfc.session", "next", str(handoff)]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    assert "1. Do the thing." in out and "Session record" not in out


@pytest.mark.req("REQ-013")
def test_end_script_fails_when_the_handoff_check_fails() -> None:
    script = (Path(__file__).resolve().parents[1] / "scripts/session_end.sh").read_text()
    assert 'uv run python -m tfc.session check && echo "current" || fails=1' in script
    assert script.rstrip().endswith("exit $fails")
