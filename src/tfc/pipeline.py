"""One tenant file in, one result out: extract -> check citations -> apply rules."""

import re
import time
from collections.abc import Callable
from pathlib import Path

from tfc.citations import check_citation
from tfc.model import Model, cost_usd, number_lines
from tfc.results import FieldResult, FileResult, RuleOut
from tfc.rules import RuleResult, Status, income_matches, signature_on_time
from tfc.schema import CitedValue, parse_date, parse_money


def _label(text: str, label: str) -> str:
    match = re.search(rf"^{re.escape(label)}\s*(.*)$", text, re.MULTILINE)
    return match.group(1).strip() if match else ""


def _field(name: str, value: CitedValue, lines: list[str]) -> FieldResult:
    check = check_citation(value, lines, name)
    return FieldResult(
        text=value.text,
        document=value.document,
        line=value.line,
        citation_ok=check.ok,
        citation_reason=check.reason,
        source_line=lines[value.line - 1] if check.ok and value.line else None,
    )


def _guarded(
    rule: str, inputs: dict[str, FieldResult], apply: Callable[[], RuleResult]
) -> RuleResult:
    """A rule only runs on values whose citations checked out."""
    for name, field in inputs.items():
        if not field.citation_ok:
            return RuleResult(
                rule,
                Status.NEEDS_REVIEW,
                f"{name} failed the citation check: {field.citation_reason}",
            )
    return apply()


def check_file(path: Path, model: Model) -> FileResult:
    text = path.read_text()
    lines = text.split("\n")

    started = time.perf_counter()
    result = model.extract(number_lines(text))
    seconds = time.perf_counter() - started

    ex = result.extraction
    fields = {
        "certified_income": _field("certified_income", ex.certified_income, lines),
        "verified_income": _field("verified_income", ex.verified_income, lines),
        "effective_date": _field("effective_date", ex.effective_date, lines),
        "signature_date": _field("signature_date", ex.signature_date, lines),
    }
    f = fields  # short name for the lines below
    certified = parse_money(f["certified_income"].text) if f["certified_income"].text else None
    verified = parse_money(f["verified_income"].text) if f["verified_income"].text else None
    effective = parse_date(f["effective_date"].text) if f["effective_date"].text else None
    signature = parse_date(f["signature_date"].text) if f["signature_date"].text else None

    rules = [
        _guarded(
            "income_matches",
            {"certified income": f["certified_income"], "verified income": f["verified_income"]},
            lambda: income_matches(certified, verified),
        ),
        _guarded(
            "signature_on_time",
            {"effective date": f["effective_date"], "signature date": f["signature_date"]},
            lambda: signature_on_time(signature, effective),
        ),
    ]
    # A signature date that is written but unreadable must not count as "missing".
    if f["signature_date"].text and signature is None and f["signature_date"].citation_ok:
        rules[1] = RuleResult(
            "signature_on_time",
            Status.NEEDS_REVIEW,
            f"signature date '{f['signature_date'].text}' is not a date",
        )

    statuses = {r.status for r in rules}
    overall = (
        Status.NOT_MET
        if Status.NOT_MET in statuses
        else Status.NEEDS_REVIEW
        if Status.NEEDS_REVIEW in statuses
        else Status.MET
    )
    return FileResult(
        id=path.stem,
        unit=m.group(1) if (m := re.search(r"Unit (\S+)", text)) else "",
        head_of_household=_label(text, "Head of household:"),
        fields=fields,
        rules=[RuleOut(rule=r.rule, status=r.status.value, reason=r.reason) for r in rules],
        overall=overall.value,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        seconds=round(seconds, 2),
        cost_usd=round(cost_usd(model.name, result.input_tokens, result.output_tokens), 5),
        document_text=text,
    )
