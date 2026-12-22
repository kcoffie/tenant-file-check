# tenant-file-check

**A thin, working slice of an AI feature for auditors:** an LLM reads affordable-housing tenant
files, extracts the fields an auditor checks **with a citation for every value**, Python verifies
each citation, and plain Python rules (no model) decide compliance.

Built in one two-hour session to show *how* I run AI-first work: prototype the UI with
stakeholders, keep the model's job small, and put gates around everything.
Synthetic data only. This is a prototype, not a product.

**Dashboard prototype (live):** https://kcoffie.github.io/tenant-file-check/ (click any row to drill in)

---

## The idea in four lines
1. **The model extracts; Python decides.** The LLM copies values verbatim and names the document
   and line. It never makes the compliance call.
2. **Every value is cited and checked.** If the value isn't on the cited line, it can't be "Met";
   it becomes **Needs review**.
3. **The auditor stays the decision-maker.** Each file is Met, Not met or Needs review, with the
   reason and the source line, and the auditor accepts or overrides with a note.
4. **Measured, not demoed.** Tokens, seconds and cost per file are logged; planted defects are
   an eval set with known answers.

## How it flows
```
tenant file (.txt)  ->  LLM extraction  ->  citation check  ->  rules (plain Python)  ->  table + results.json
  HUD-50059 +            value + doc +       value must be       income matches,           Met / Not met /
  income verification    line per field      on cited line       signature on time         Needs review
```

## What's here
| Piece | Where | Status |
|---|---|---|
| 5 synthetic tenant files, 2 with planted defects | `data/tenants/`, labels in `data/expected.json` | done |
| Schema: value + document + line per field | `src/tfc/schema.py` | done |
| Compliance rules: plain Python, **specified, owned and approved by me** | `src/tfc/rules.py` | done |
| Model behind one interface (real Claude + fake for tests) | `src/tfc/model.py` | done |
| Citation check | `src/tfc/citations.py` | done |
| CLI: table per file, tokens and seconds, run log | `src/tfc/cli.py` | done |
| Stakeholder dashboard (sample data, same JSON contract) | `docs/index.html` | done (sample data) |
| Review log: what the fresh-context reviewer caught | `docs/REVIEW_LOG.md` | done (2 real bugs found and fixed) |

## The gates (the engineering process)
The agents are my engineering team; the gates are how I trust their work.

| Gate | What it catches | Where |
|---|---|---|
| `ruff check` + `ruff format --check` | lint, dead code, style drift | pre-commit hook + CI |
| `mypy --strict` | wrong types, unhandled `None` | pre-commit hook + CI |
| `pytest` with a **fake model** | rule and citation bugs, no API calls, no cost | pre-commit hook + CI |
| Eval gate | the 5 files must give the labelled results in `data/expected.json` | inside pytest |
| Tests seen failing first | tests that pass no matter what (bogus tests) | rule tests were written from the spec and ran red before the rules existed |
| Citation check | hallucinated or misplaced values | at runtime, every value |
| Fresh-context reviewer (`.claude/agents/reviewer.md`) | what the builder can't see in its own work | before every PR is opened, logged in `docs/REVIEW_LOG.md`; CI blocks the merge of a branch with no recorded approval (REQ-011) |
| Fresh-context architect (`.claude/agents/architect.md`) | design choices that are expensive to undo | before code, for a new data source, model, document type or rule |

One script, [`scripts/gate.sh`](scripts/gate.sh), runs locally and in CI, so the gates mean the same thing in both places.
CI's required `gates` check adds one step of its own: a branch fails until a reviewer approval is recorded for it (REQ-011).
The full order of work is in [`docs/ENGINEERING_PROCESS.md`](docs/ENGINEERING_PROCESS.md), including the day the process slipped.

## Gate scorecard: are the gates doing their jobs?
Every defect found today (each must or should review finding, and each build break), scored by the gate that caught it and the gate that should have.
Full rows in [`docs/LEDGER.md`](docs/LEDGER.md); a test keeps this table in step with them.

| Gate | Caught | Should have caught |
|---|---|---|
| reviewer | 31 | 0 |
| owner | 1 | 0 |
| hook | 2 | 0 |
| build | 1 | 18 |
| test | 1 | 13 |
| mutation | 2 | 1 |
| architect | 0 | 2 |
| CI | 0 | 1 |
| runtime | 0 | 0 |
| **Escaped to main** | **9** | |

**Headline:** the reviewer caught 31 of 38; 13 of 38 should have been caught by a test; 9 reached main.

About half the findings (18 of 38) should never have been written: mostly docs and claims that
said more than the code did, which the building agent should have checked. Tests missed 13 they
should have caught, and the code bugs that mattered were all test gaps: the tests were written for
a model that behaves, not one that cites the wrong field. Every escape to main predates running the
review before the PR (REQ-011) except one: the branch-name gap, documented and still open.

## Why the dashboard came first
On a real AI project, stakeholders react to a screen, not to a pipeline. The dashboard is what an
auditor would open on an engagement: the overview (how many files, how many exceptions), what needs
their attention first, and a click into any file to see each value, its cited source line
highlighted in the document, the rule results, and an accept/override decision. It runs on a fake
24-file engagement today; the real pipeline writes the **same JSON shape**, so the prototype and the
product share one data contract from day one.

## What I'd do differently in production
- **Data stays in the firm's cloud.** Real tenant files hold income and identity data; the model
  would run inside the firm's own cloud tenancy with managed identity, not a public API key. That's
  why the model sits behind one small interface.
- **Reproducible evidence.** Pin the model version, version the prompt, store the raw response
  with each result, keep an audit log of auditor decisions.
- **A real eval set.** Five files prove the loop; production needs hundreds of labelled files,
  scored on every prompt or model change.

## Run it
```bash
uv sync                      # Python 3.12, deps
git config core.hooksPath .githooks   # turn on the pre-commit gate
./scripts/gate.sh            # all gates
cp .env.example .env         # add ANTHROPIC_API_KEY (git-ignored)
uv run tfc                   # check data/tenants/, print the table, write docs/results.json
cd docs && python3 -m http.server   # dashboard at http://localhost:8000
./scripts/session_start.sh   # start of a working session (end: ./scripts/session_end.sh)
```

## Results
Real model (`claude-opus-5-5`, prompt `41536cff`) on all 5 files, run 3 times on 12-22, then once more
after the reviewer's fixes made the citation check stricter. Run logs are in `runs/`.

| Measure | Result |
|---|---|
| Planted defects caught | **2 of 2** in every run (T02 income mismatch, T04 missing signature date) |
| False alarms | **0** (T03's $20 gap stays inside the $24 tolerance) |
| Citations verified | 19 of 19 values per run; the one blank (T04 signature) was correctly reported as blank |
| Seconds per file | 2.0 to 2.1 average |
| Cost per file | about $0.009 (about 1,600 tokens) |
| Run-to-run variance | none: the same statuses and citations in all 4 runs |

**What runs:** `uv run tfc` reads five tenant files, extracts four cited values per file, checks
every citation in Python, applies two plain-Python rules, and writes a table, a run log and the
dashboard's "Latest real run" data.
**What broke:** see `docs/LOG.md`, and [`docs/LEDGER.md`](docs/LEDGER.md) for which gate caught each defect
and which should have. The scores are in the Gate scorecard above. Each break was caught by a gate or by checking a result
instead of trusting it.
**Not proven yet:** five clean synthetic files say nothing about scanned PDFs, messy layouts or
real volume. The next step is a labelled eval set of real (de-identified) files.
