"""Session routine checks (REQ-013). Pure functions; the shell scripts call `main`."""

import os
import re
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
UPDATED = re.compile(r"^Last updated: (\d{4}-\d{2}-\d{2})", re.MULTILINE)
NEXT = "## Next session"


def today(now: datetime | None = None) -> date:
    """Today in Pacific time (the business day). TFC_TODAY overrides it, for tests."""
    if override := os.environ.get("TFC_TODAY"):
        return date.fromisoformat(override)
    return (now or datetime.now(ZoneInfo("UTC"))).astimezone(ZoneInfo("America/Los_Angeles")).date()


def handoff_problems(text: str, on: date) -> list[str]:
    """What is wrong with the handoff at the end of a session on `on` (empty list = fine)."""
    problems = []
    match = UPDATED.search(text)
    if not match:
        problems.append("no 'Last updated: YYYY-MM-DD' line")
    elif match.group(1) != on.isoformat():
        problems.append(f"last updated {match.group(1)}, not today ({on.isoformat()})")
    if NEXT not in text:
        problems.append(f"no '{NEXT}' section")
    elif not re.search(r"^1\. ", next_steps(text), re.MULTILINE):
        problems.append("the next-session section has no numbered steps")
    return problems


def next_steps(text: str) -> str:
    """The '## Next session' section, up to the next '## ' heading."""
    if NEXT not in text:
        return ""
    body = text.split(NEXT, 1)[1]
    return NEXT + body.split("\n## ", 1)[0]


def main() -> None:
    """`python -m tfc.session next` prints the next steps; `check [path]` checks the handoff."""
    path = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "docs/HANDOFF.md"
    handoff = path.read_text()
    if sys.argv[1:2] == ["next"]:
        print(next_steps(handoff) or "(docs/HANDOFF.md has no next-session section)")
        return
    problems = handoff_problems(handoff, today())
    for p in problems:
        print(f"FAIL handoff: {p}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
