"""Compliance rules. Plain Python, written by hand, no model involved.

Each rule gets values that already passed the citation check (None means the
value was not found in the file) and returns Met, Not met or Needs review,
with a reason an auditor can read.
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum


class Status(StrEnum):
    MET = "Met"
    NOT_MET = "Not met"
    NEEDS_REVIEW = "Needs review"


@dataclass(frozen=True)
class RuleResult:
    rule: str
    status: Status
    reason: str


# Largest allowed difference between certified and verified income, in dollars.
# Your call. The eval needs T03 ($20 apart) to pass and T02 ($7,200 apart) to fail.
INCOME_TOLERANCE = Decimal("24")


def income_matches(certified: Decimal | None, verified: Decimal | None) -> RuleResult:
    """Certified income on the HUD-50059 matches the verified income.

    - Either value missing          -> Needs review
    - Difference <= INCOME_TOLERANCE -> Met
    - Difference >  INCOME_TOLERANCE -> Not met
    Use rule="income_matches".
    """
    if certified is None or verified is None:
        return RuleResult(
            "income_matches", Status.NEEDS_REVIEW, "Certified or verified income is missing."
        )
    difference = abs(certified - verified)
    if difference <= INCOME_TOLERANCE:
        return RuleResult(
            "income_matches",
            Status.MET,
            f"Certified ${certified:,} and verified ${verified:,} agree "
            f"within ${INCOME_TOLERANCE:,}.",
        )
    return RuleResult(
        "income_matches",
        Status.NOT_MET,
        f"Certified ${certified:,} vs verified ${verified:,}: "
        f"${difference:,} apart, over the ${INCOME_TOLERANCE:,} tolerance.",
    )


def signature_on_time(signature: date | None, effective: date | None) -> RuleResult:
    """The head of household signed, on or before the effective date.

    - Effective date missing          -> Needs review
    - Signature date missing          -> Not met
    - Signature after effective date  -> Not met
    - Signature on or before it       -> Met
    Use rule="signature_on_time".
    """
    if effective is None:
        return RuleResult(
            "signature_on_time",
            Status.NEEDS_REVIEW,
            "Effective date is missing, so timing can't be checked.",
        )
    if signature is None:
        return RuleResult(
            "signature_on_time", Status.NOT_MET, "No signature date on the HUD-50059."
        )
    if signature > effective:
        return RuleResult(
            "signature_on_time",
            Status.NOT_MET,
            f"Signed {signature:%m/%d/%Y}, after the effective date {effective:%m/%d/%Y}.",
        )
    return RuleResult(
        "signature_on_time",
        Status.MET,
        f"Signed {signature:%m/%d/%Y}, on or before the effective date {effective:%m/%d/%Y}.",
    )
