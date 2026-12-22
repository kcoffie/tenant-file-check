"""Check every tenant file, print a table per file, log the run, score it.

uv run tfc            real model (needs ANTHROPIC_API_KEY in .env)
uv run tfc --fake     fake model: no network, no cost
"""

import argparse
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

from tfc.evaluate import load_expected, score
from tfc.model import PROMPT_VERSION, ClaudeModel, FakeModel, Model
from tfc.pipeline import check_file
from tfc.results import Engagement, FileResult, Results
from tfc.rules import INCOME_TOLERANCE

ROOT = Path(__file__).resolve().parents[2]
ICON = {"Met": "✓", "Not met": "✕", "Needs review": "?"}


def print_file(r: FileResult) -> None:
    print(f"\n{r.id}  Unit {r.unit}  {r.head_of_household}  ->  {ICON[r.overall]} {r.overall}")
    print(f"  {'rule':<20} {'status':<14} reason")
    for rule in r.rules:
        print(f"  {rule.rule:<20} {ICON[rule.status]} {rule.status:<12} {rule.reason}")
    print(f"  {'field':<20} {'value':<14} citation")
    for name, field in r.fields.items():
        where = f"{field.document} line {field.line}" if field.line else "-"
        mark = "✓" if field.citation_ok else "✕"
        print(f"  {name:<20} {field.text or '(blank)':<14} {mark} {where}")
    tokens = r.input_tokens + r.output_tokens
    print(f"  tokens {tokens:,}  seconds {r.seconds:.2f}  cost ${r.cost_usd:.4f}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fake", action="store_true", help="use the fake model")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    model: Model = FakeModel() if args.fake else ClaudeModel()
    now = datetime.now(ZoneInfo("America/Los_Angeles"))

    results = [check_file(p, model) for p in sorted((ROOT / "data/tenants").glob("*.txt"))]
    for r in results:
        print_file(r)

    s = score(results, load_expected(ROOT / "data/expected.json"))
    n = len(results)
    cost = sum(r.cost_usd for r in results)
    secs = sum(r.seconds for r in results)
    print(f"\nModel {model.name}, prompt {PROMPT_VERSION}")
    print(f"Planted defects caught: {s.caught} of {s.planted}.  False alarms: {s.false_alarms}.")
    for m in s.mismatches:
        print(f"  mismatch: {m}")
    print(f"Seconds per file: {secs / n:.2f}.  Cost: ${cost:.4f} total, ${cost / n:.4f} per file.")

    runs = ROOT / "runs"
    runs.mkdir(exist_ok=True)
    log = runs / f"{now:%Y%m%d-%H%M%S}-{model.name}.jsonl"
    with log.open("w") as out:
        for r in results:
            row = r.model_dump(exclude={"document_text"})
            row |= {"model": model.name, "prompt_version": PROMPT_VERSION, "at": now.isoformat()}
            out.write(json.dumps(row) + "\n")
    print(f"Run log: {log.relative_to(ROOT)}")

    if not args.fake:
        published = Results(
            engagement=Engagement(
                property="Maple Court Apartments (fictional)",
                scope="Five synthetic tenant files, latest real-model run",
                source="real run",
                model=model.name,
                prompt_version=PROMPT_VERSION,
                generated_at=now.isoformat(timespec="seconds"),
                income_tolerance=float(INCOME_TOLERANCE),
            ),
            files=results,
        )
        (ROOT / "docs/results.json").write_text(published.model_dump_json(indent=1) + "\n")
        print("Dashboard data: docs/results.json")
