"""CI gate: a branch needs a recorded fresh-context review with no "must" (REQ-011).

The reviewer agent ends every review with a REVIEW-SUMMARY block; it is pasted into
docs/REVIEW_LOG.md. The latest block for the branch decides.
"""

import re
import sys
from dataclasses import dataclass
from pathlib import Path

BLOCK = re.compile(
    r"REVIEW-SUMMARY\s*\nref:\s*(?P<ref>\S+)\s*\nverdict:\s*(?P<verdict>\S+)\s*\nmust:\s*(?P<must>\d+)"
)


@dataclass(frozen=True)
class GateResult:
    ok: bool
    reason: str


def check(log_text: str, branch: str) -> GateResult:
    # No name is waved through here: CI skips this step only for pushes to this repo's main.
    blocks = [m for m in BLOCK.finditer(log_text) if m.group("ref") == branch]
    if not blocks:
        return GateResult(False, f"no review recorded for '{branch}' in docs/REVIEW_LOG.md")
    last = blocks[-1]
    must = int(last.group("must"))
    if last.group("verdict") != "approve" or must != 0:
        return GateResult(
            False, f"latest review of '{branch}': verdict: {last.group('verdict')}, must: {must}"
        )
    return GateResult(True, f"'{branch}' approved by the reviewer with no must")


def main() -> None:
    default_log = Path(__file__).resolve().parents[2] / "docs/REVIEW_LOG.md"
    log = Path(sys.argv[2]) if len(sys.argv) > 2 else default_log
    result = check(log.read_text(), sys.argv[1])
    print(("PASS: " if result.ok else "FAIL: ") + result.reason)
    sys.exit(0 if result.ok else 1)


if __name__ == "__main__":
    main()
