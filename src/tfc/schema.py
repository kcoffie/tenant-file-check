"""The fields we extract from a tenant file, each with where it came from.

The model copies a value's text exactly as written and names the document and
line it came from. Python (not the model) turns that text into money or a date.
"""

from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from pydantic import BaseModel, Field


class CitedValue(BaseModel):
    """One value, copied verbatim, with its source. All None = not found in the file."""

    text: str | None = Field(description="The value exactly as written, e.g. '$34,200.00'")
    document: str | None = Field(
        description="Document name from its '=== DOCUMENT: ... ===' header"
    )
    line: int | None = Field(default=None, ge=1, description="1-based line number in the file")


class Extraction(BaseModel):
    """What the model returns for one tenant file."""

    certified_income: CitedValue = Field(
        description="Total annual household income on the HUD-50059 certification"
    )
    verified_income: CitedValue = Field(
        description="Gross annual earnings on the employment verification"
    )
    effective_date: CitedValue = Field(description="Effective date of the HUD-50059 certification")
    signature_date: CitedValue = Field(
        description="Date the head of household signed the HUD-50059; null if blank"
    )


def parse_money(text: str) -> Decimal | None:
    """'$34,200.00' -> Decimal('34200.00'). None if it isn't a money amount."""
    cleaned = text.replace("$", "").replace(",", "").strip()
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        return None


def parse_date(text: str) -> date | None:
    """'01/01/2027' -> date(2027, 1, 1). None if it isn't MM/DD/YYYY."""
    try:
        return datetime.strptime(text.strip(), "%m/%d/%Y").date()
    except ValueError:
        return None
