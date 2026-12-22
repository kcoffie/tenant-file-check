# Requirements

Every test names the requirement it covers with `@pytest.mark.req("REQ-00x")`.
`tests/test_traceability.py` is a gate: a test with no requirement, a requirement
that doesn't exist, or a **done** requirement with no test fails the build.

Status is `planned` until the code lands, then `done`.

| ID | Requirement | Acceptance | Status |
|---|---|---|---|
| REQ-001 | Five synthetic tenant files, each with an income certification (HUD-50059) and an income verification; two hold planted defects | 5 files in `data/tenants/`, both document headers in each, labels for all 5 in `data/expected.json`, exactly 2 files labelled with a "Not met" | done |
| REQ-002 | A schema for household income (certified and verified), effective date and signature date, each with the document and line it came from | `Extraction` in `src/tfc/schema.py`; money and dates parsed by Python, not the model | done |
| REQ-003 | LLM extraction behind one small interface, so a fake model can stand in for tests; the API key comes from a git-ignored `.env` | `Model` protocol with `ClaudeModel` and `FakeModel`; tests never call the API | done |
| REQ-004 | A citation check that rejects any value not found on its cited line, or a line outside the cited document | Rejected values become "Needs review", never "Met" | done |
| REQ-005 | Rule: certified income matches verified income within a tolerance | Plain Python, no model; Met / Not met / Needs review with a reason | done |
| REQ-006 | Rule: the signature date is present and on or before the effective date | Plain Python, no model; Met / Not met / Needs review with a reason | done |
| REQ-007 | Output: a table per file with Met / Not met / Needs review, the citation, and tokens and seconds per file | `uv run tfc` prints it and writes a run log line per file | done |
| REQ-008 | Eval: the run over the five files gives the labelled results | Fake-model run matches `data/expected.json`; real-model result recorded in the README | done |
| REQ-009 | The dashboard and the pipeline share one results format | `docs/sample-results.json` and `docs/results.json` both validate against the same pydantic model | done |
| REQ-010 | Nothing secret or real in the repo | `.env` is git-ignored; data files are marked synthetic | done |
| REQ-011 | No branch reaches a PR without a recorded fresh-context review that has no "must" finding | CI fails any branch or PR (only a push to this repo's main is skipped) unless `docs/REVIEW_LOG.md` holds a `REVIEW-SUMMARY` for it whose latest entry has `verdict: approve` and `must: 0` | done |
| REQ-012 | A ledger shows which gate caught each defect and which should have, so weak gates are visible | `docs/LEDGER.md` rows plus a scorecard that a test recomputes from the rows | done |
| REQ-013 | Sessions start and end the same way every time, and a session can't end with a stale handoff | `scripts/session_start.sh`, `scripts/session_end.sh` and the `/session-start` and `/session-end` skills; the end check fails on a handoff not dated today or with no numbered next steps | done |
