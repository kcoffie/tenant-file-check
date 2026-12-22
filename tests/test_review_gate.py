"""REQ-011: CI refuses a branch with no recorded fresh-context review, or one with a must."""

import subprocess
import sys
from pathlib import Path

import pytest

from tfc.review_gate import check

APPROVED = """
REVIEW-SUMMARY
ref: feat/x
verdict: approve
must: 0
should: 2
nit: 1
"""

BLOCKED = """
REVIEW-SUMMARY
ref: feat/x
verdict: changes-requested
must: 1
should: 0
nit: 0
"""


@pytest.mark.req("REQ-011")
def test_branch_with_approved_review_passes() -> None:
    assert check(APPROVED, "feat/x").ok


@pytest.mark.req("REQ-011")
def test_branch_with_no_review_fails() -> None:
    result = check(APPROVED, "feat/other")
    assert not result.ok
    assert "no review recorded" in result.reason


@pytest.mark.req("REQ-011")
def test_branch_with_a_must_fails() -> None:
    result = check(BLOCKED, "feat/x")
    assert not result.ok
    assert "must: 1" in result.reason


@pytest.mark.req("REQ-011")
def test_latest_review_wins() -> None:
    assert check(BLOCKED + APPROVED, "feat/x").ok
    assert not check(APPROVED + BLOCKED, "feat/x").ok


@pytest.mark.req("REQ-011")
def test_approve_verdict_with_a_must_still_fails() -> None:
    assert not check(APPROVED.replace("must: 0", "must: 2"), "feat/x").ok


@pytest.mark.req("REQ-011")
def test_ref_must_match_exactly() -> None:
    assert not check(APPROVED, "feat/x-2").ok
    assert not check(APPROVED, "feat").ok


@pytest.mark.req("REQ-011")
def test_no_branch_name_is_waved_through() -> None:
    # A fork's PR can come from a branch called "main"; CI, not check(), skips this repo's main.
    for name in ("main", "fix/main", "v1.0"):
        assert not check("", name).ok


@pytest.mark.req("REQ-011")
@pytest.mark.parametrize(("branch", "code"), [("feat/x", 0), ("feat/other", 1)])
def test_command_exit_code_follows_the_check(tmp_path: Path, branch: str, code: int) -> None:
    log = tmp_path / "REVIEW_LOG.md"
    log.write_text(APPROVED)
    cmd = [sys.executable, "-m", "tfc.review_gate", branch, str(log)]
    assert subprocess.run(cmd, capture_output=True).returncode == code


@pytest.mark.req("REQ-011")
def test_ci_skips_the_check_only_for_pushes_to_main() -> None:
    workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml").read_text()
    assert "if: github.event_name != 'push' || github.ref_name != 'main'" in workflow
    step = workflow[workflow.index("- name: review recorded") :]
    assert "BRANCH: ${{ github.head_ref || github.ref_name }}" in step
    assert step.rstrip().endswith('run: uv run python -m tfc.review_gate "$BRANCH"')
    assert "continue-on-error" not in workflow
    assert "|| true" not in workflow


@pytest.mark.req("REQ-011")
def test_changes_requested_with_zero_must_still_fails() -> None:
    assert not check(BLOCKED.replace("must: 1", "must: 0"), "feat/x").ok
