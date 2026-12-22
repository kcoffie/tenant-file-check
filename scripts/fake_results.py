"""Write docs/sample-results.json: a fake 24-file engagement for the dashboard prototype.

Same shape the real pipeline writes to docs/results.json, so the prototype and
the pipeline share one data contract. Everything here is invented.
"""

import json
import random
from pathlib import Path

random.seed(7)

FIRST = [
    "Avery",
    "Blake",
    "Casey",
    "Devon",
    "Emery",
    "Finley",
    "Gray",
    "Harper",
    "Indy",
    "Jules",
    "Kai",
    "Lane",
    "Morgan",
    "Noel",
    "Oakley",
    "Parker",
    "Quinn",
    "Reese",
    "Sage",
    "Tatum",
    "Umber",
    "Vale",
    "Wren",
    "Yael",
]
LAST = ["Sample", "Example", "Placeholder", "Testcase", "Mockup", "Fixture", "Dummy", "Stub"]
EMPLOYERS = [
    "Lakeside Grocery",
    "Northgate Clinic",
    "Riverbend Transit",
    "Hillcrest Schools",
    "Pine Street Bakery",
    "Harbor Logistics",
    "Elm Care Home",
    "Summit Hardware",
]
CERT = "HUD-50059 Owner's Certification of Compliance"
VERIF = "Verification of Employment"

# (kind, how many): what each fake file looks like
PLAN = [
    ("clean", 16),
    ("income_mismatch", 3),
    ("no_signature", 2),
    ("late_signature", 1),
    ("bad_citation", 2),
]


def money(n: int) -> str:
    return f"${n:,}.00"


def tenant_text(fid, name, unit, members, cert, eff, sig, employer, verified, vdate):
    return "\n".join(
        [
            "SYNTHETIC TEST DATA - not a real person, property or employer.",
            f"Tenant file {fid} - Maple Court Apartments (fictional), Unit {unit}",
            "",
            f"=== DOCUMENT: {CERT} ===",
            "Section A - Household",
            f"Head of household: {name}",
            f"Household members: {members}",
            "Section B - Certification",
            "Type of action: Annual recertification",
            f"Effective date: {eff}",
            "Section C - Income",
            f"Total annual household income: {cert}",
            "Section D - Signatures",
            f"Head of household signature: {name} (signed)",
            f"Date signed: {sig}",
            "Owner/agent signature: Property Manager (signed)",
            "",
            f"=== DOCUMENT: {VERIF} ===",
            f"Employer: {employer} (fictional)",
            f"Employee: {name}",
            "Position: Full-time",
            f"Gross annual earnings: {verified}",
            "Verified by: Payroll Office",
            f"Date verified: {vdate}",
        ]
    )


def field(text, doc, line, ok, lines):
    return {
        "text": text,
        "document": doc if text else None,
        "line": line if text else None,
        "citation_ok": ok,
        "source_line": lines[line - 1] if line else None,
    }


def make(i, kind):
    fid = f"F{i:02d}"
    name = f"{FIRST[i % len(FIRST)]} {LAST[i % len(LAST)]}"
    unit = str(100 + (i * 37) % 400)
    month = 1 + i % 3
    eff = f"{month:02d}/01/2027"
    sig = f"{12 if month == 1 else month - 1:02d}/{10 + i % 15:02d}/{2026 if month == 1 else 2027}"
    base = random.randrange(18000, 52000, 20)
    verified = base
    if kind == "income_mismatch":
        verified = base + random.choice([4800, 6200, 9100])
    if kind == "no_signature":
        sig = ""
    if kind == "late_signature":
        sig = f"{month:02d}/09/2027"
    lines = tenant_text(
        fid,
        name,
        unit,
        1 + i % 4,
        money(base),
        eff,
        sig,
        EMPLOYERS[i % len(EMPLOYERS)],
        money(verified),
        "11/20/2026",
    ).split("\n")

    income_ok = kind != "bad_citation"
    fields = {
        "certified_income": field(money(base), CERT, 12 if income_ok else 7, income_ok, lines),
        "verified_income": field(money(verified), VERIF, 22, True, lines),
        "effective_date": field(eff, CERT, 10, True, lines),
        "signature_date": field(sig or None, CERT, 15, True, lines),
    }
    diff = abs(verified - base)
    if not income_ok:
        income = (
            "Needs review",
            "Certified income failed the citation check: the cited line "
            "does not contain the value.",
        )
    elif diff > 50:
        income = (
            "Not met",
            f"Certified {money(base)} vs verified {money(verified)}: "
            f"${diff:,} apart, over the $50 tolerance.",
        )
    else:
        income = ("Met", f"Certified and verified income agree ({money(base)}).")
    if not sig:
        signature = ("Not met", "No signature date on the HUD-50059.")
    elif kind == "late_signature":
        signature = ("Not met", f"Signed {sig}, after the effective date {eff}.")
    else:
        signature = ("Met", f"Signed {sig}, on or before the effective date {eff}.")
    rules = [
        {"rule": "income_matches", "status": income[0], "reason": income[1]},
        {"rule": "signature_on_time", "status": signature[0], "reason": signature[1]},
    ]
    statuses = {r["status"] for r in rules}
    overall = (
        "Not met"
        if "Not met" in statuses
        else "Needs review"
        if "Needs review" in statuses
        else "Met"
    )
    tin, tout = random.randint(1150, 1350), random.randint(160, 230)
    return {
        "id": fid,
        "unit": unit,
        "head_of_household": name,
        "fields": fields,
        "rules": rules,
        "overall": overall,
        "input_tokens": tin,
        "output_tokens": tout,
        "seconds": round(random.uniform(2.1, 4.8), 2),
        "cost_usd": round(tin * 3e-6 + tout * 15e-6, 5),
        "document_text": "\n".join(lines),
    }


kinds = [k for k, n in PLAN for _ in range(n)]
random.shuffle(kinds)
files = [make(i + 1, k) for i, k in enumerate(kinds)]
out = {
    "engagement": {
        "property": "Maple Court Apartments (fictional)",
        "scope": "Annual recertifications effective Jan-Mar 2027",
        "source": "sample",
        "model": "fake",
        "prompt_version": "n/a",
        "generated_at": "2026-12-22T09:00:00-08:00",
        "income_tolerance": 50,
    },
    "files": files,
}
Path("docs/sample-results.json").write_text(json.dumps(out, indent=1) + "\n")
print(f"wrote {len(files)} fake files")
