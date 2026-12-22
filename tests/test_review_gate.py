"""REQ-011: CI refuses a branch with no recorded fresh-context review, or one with a must."""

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
def test_main_needs_no_review_entry() -> None:
    assert check("", "main").ok


@pytest.mark.req("REQ-011")
def test_changes_requested_with_zero_must_still_fails() -> None:
    assert not check(BLOCKED.replace("must: 1", "must: 0"), "feat/x").ok
