"""Check every citation against the file itself. The model's word is not enough.

A citation passes only if the cited line exists, sits inside the document
that field must come from, is that field's labelled line, and holds exactly
the value the model copied (the whole value, not a piece of it).
"""

import re
from dataclasses import dataclass

from tfc.schema import CitedValue

HEADER = re.compile(r"^=== DOCUMENT: (.+) ===$")

# Where each field must come from: (document name prefix, line label).
FIELDS = {
    "certified_income": ("HUD-50059", "Total annual household income:"),
    "verified_income": ("Verification of Employment", "Gross annual earnings:"),
    "effective_date": ("HUD-50059", "Effective date:"),
    "signature_date": ("HUD-50059", "Date signed:"),
}


@dataclass(frozen=True)
class CitationCheck:
    ok: bool
    reason: str


def document_ranges(lines: list[str]) -> dict[str, range]:
    """Map each document name to its line numbers (1-based, header excluded)."""
    starts = [(i + 1, m.group(1)) for i, line in enumerate(lines) if (m := HEADER.match(line))]
    ranges = {}
    for n, (start, name) in enumerate(starts):
        end = starts[n + 1][0] if n + 1 < len(starts) else len(lines) + 1
        ranges[name] = range(start + 1, end)
    return ranges


def _same_document(cited: str, actual: str) -> bool:
    """'HUD-50059' may stand for 'HUD-50059 Owner's Certification of Compliance'."""
    return actual.casefold().startswith(cited.strip().casefold())


def check_citation(value: CitedValue, lines: list[str], field: str) -> CitationCheck:
    expected_document, label = FIELDS[field]
    if value.text is None:
        return CitationCheck(True, "no value claimed")
    if not value.text.strip():
        return CitationCheck(False, "empty value")
    if value.line is None or not 1 <= value.line <= len(lines):
        return CitationCheck(False, f"cited line {value.line} is not in the file")
    if value.document is None:
        return CitationCheck(False, "no document cited")
    ranges = document_ranges(lines)
    matches = [name for name in ranges if _same_document(value.document, name)]
    if len(matches) != 1:
        return CitationCheck(False, f"cited document '{value.document}' is not in the file")
    if not _same_document(expected_document, matches[0]):
        return CitationCheck(False, f"{field} must come from '{expected_document}'")
    if value.line not in ranges[matches[0]]:
        return CitationCheck(False, f"line {value.line} is not inside '{matches[0]}'")
    line = lines[value.line - 1]
    if not line.startswith(label):
        return CitationCheck(False, f"line {value.line} is not the '{label}' line")
    if line[len(label) :].strip() != value.text.strip():
        return CitationCheck(False, f"'{value.text}' is not the value on line {value.line}")
    return CitationCheck(True, "value found on the cited line")
