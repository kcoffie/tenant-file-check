# tenant-file-check

A prototype that checks synthetic affordable-housing tenant files for an auditor.
An LLM **extracts** fields with a citation for each one. Plain Python **decides** compliance.
Synthetic data only: no real people, addresses or organizations, ever.

## How we work
- Process: `docs/ENGINEERING_PROCESS.md` (requirement, design note for big changes, tests first, code, review, PR).
- Plan first, then small commits (`type: description`).
- `src/tfc/rules.py` belongs to the owner. The owner specifies each rule (docstring and tests first), sets the tolerance, and approves every line. Agents propose code there only when asked, and never change it unprompted.
- Keep every line explainable. No framework where a function will do.
- The model sits behind `Model` in `src/tfc/model.py`. Tests use `FakeModel`; tests never call the real API.
- A value whose citation doesn't check out is never "Met": it becomes "Needs review".

## Sessions
Start with `/session-start` (`scripts/session_start.sh`); end with `/session-end`, which rewrites
`docs/HANDOFF.md` and finishes with `scripts/session_end.sh` exiting 0.

## Gates (`./scripts/gate.sh`, run by the pre-commit hook and CI)
1. `ruff check` and `ruff format --check`: lint and style.
2. `mypy` (strict): types.
3. `pytest`: rules, citation check, pipeline on `FakeModel`.
4. Eval gate (inside pytest): the fake-model run over `data/tenants/` must match `data/expected.json`.

## Definition of done
- All gates green locally and in CI.
- Each new test was seen failing first (break the code, watch it go red, restore).
- Before the PR is opened, the `reviewer` agent (`.claude/agents/reviewer.md`) reviews the branch in a fresh context and returns must / should / nit. The builder never reviews its own work. No PR opens with a `must` outstanding. Paste the `REVIEW-SUMMARY` into `docs/REVIEW_LOG.md`: CI blocks the merge until the latest one says approve with must 0 (REQ-011). Every finding is logged in `docs/REVIEW_LOG.md` and fixed, or answered with a reason.
- A new data source, model, document type or rule starts with a design note reviewed by the `architect` agent (`.claude/agents/architect.md`) before code.
- Every defect found is added to `docs/LEDGER.md` (caught by, should have been caught by, open for).
- A real-model run recorded: tokens, seconds and cost per file in `runs/`, summary in the README.
- README says what runs, what broke, and the numbers.
