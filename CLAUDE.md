# tenant-file-check

A prototype that checks synthetic affordable-housing tenant files for an auditor.
An LLM **extracts** fields with a citation for each one. Plain Python **decides** compliance.
Synthetic data only: no real people, addresses or organizations, ever.

## How we work
- Plan first, then small commits (`type: description`).
- The compliance rules in `src/tfc/rules.py` are written by hand by the owner. Agents review them; they don't write them.
- Keep every line explainable. No framework where a function will do.
- The model sits behind `Model` in `src/tfc/model.py`. Tests use `FakeModel`; tests never call the real API.
- A value whose citation doesn't check out is never "Met": it becomes "Needs review".

## Gates (`./scripts/gate.sh`, run by the pre-commit hook and CI)
1. `ruff check` and `ruff format --check`: lint and style.
2. `mypy` (strict): types.
3. `pytest`: rules, citation check, pipeline on `FakeModel`.
4. Eval gate (inside pytest): the fake-model run over `data/tenants/` must match `data/expected.json`.

## Definition of done
- All gates green locally and in CI.
- Each new test was seen failing first (break the code, watch it go red, restore).
- One fresh-context reviewer pass; every finding logged in `docs/REVIEW_LOG.md` with what was done.
- A real-model run recorded: tokens, seconds and cost per file in `runs/`, summary in the README.
- README says what runs, what broke, and the numbers.
