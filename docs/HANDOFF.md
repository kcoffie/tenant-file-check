# Handoff

Last updated: 2026-12-22 (end of session 2, interview day)

## State
- main at 8b1776d (PRs #9 to #17 merged, no open issues); 88 tests, 13 requirements, all done.
- Open: only this handoff's PR (branch `docs/handoff-end-of-session-2`). Merged branches were
  deleted; besides main, this branch is the only one on origin.
- Scorecard (`docs/LEDGER.md`, README): the reviewer caught 39 of 47; 16 of 47 should have been
  caught by a test; 10 reached main. All but two before CI started enforcing the review (PR #13):
  the branch-name gap, documented and still open (step 3), and a wrong branch count in the
  session 1 handoff, fixed here.
- Tests: all gates green (ruff, mypy strict, pytest with the eval gate); every test is tied to a
  requirement in `docs/REQUIREMENTS.md`.
- **What runs:** `uv run tfc` on five synthetic tenant files with `claude-opus-5-5`: cited
  extraction, a Python citation check, two plain-Python rules, a table, a run log in `runs/`, and
  `docs/results.json` for the dashboard (https://kcoffie.github.io/tenant-file-check/).
- **What broke:** see `docs/LOG.md`, `docs/REVIEW_LOG.md` and the scorecard in `docs/LEDGER.md`.
- **The numbers:** 2 of 2 planted defects caught, 0 false alarms, in 4 of 4 real runs, about
  2 seconds and $0.009 per file.

## Next session
0. **Merge this handoff's PR** if it is still open (owner's word), then `git pull` on main.
1. **Adversarial eval cases.** Add files and fake-model answers where the model cites the wrong
   field, the wrong document or a truncated value; the eval gate must show them as Needs review.
   Done when the ledger's "should have been a test" catches have matching eval cases.
2. **CLI smoke test** (deferred from Review 1): an output-directory option for `tfc`, then a test
   of `main(["--fake"])` writing into a temp folder. Done when REQ-007's acceptance is tested.
3. **Tie approvals to a commit** (known gap): a `commit:` line in `REVIEW-SUMMARY`; CI fails if
   code changed after it. Done when a push after approval turns the review gate red.
4. **Type the statuses** (`Literal["Met", "Not met", "Needs review"]` in `results.py`) so a typo in
   either JSON file fails REQ-009 instead of being miscounted by the dashboard (Review 8).
5. **Server-side refusal fallback** on the Claude call, if the owner wants it.
6. **Ledger to JSON** for a dashboard tab, when there's time.

## Session record
- 12-22, session 2: merged #17, deleted the merged branches, and corrected the branch count. No
  code changed. The agent suggested doing step 3 before step 2; the owner hasn't decided.
- 12-22 later: session routine (#15), "How I start a project" README section (#16), Reviews 7
  to 10. Decided to keep the sample's $50 tolerance: the README uses the $50 vs $24 gap as the
  example that values are stakeholder decisions.
- 12-22: built the slice in one session: synthetic data, schema, model interface, citation check,
  rules, pipeline, CLI, dashboard, eval gate, requirements traceability, six fresh-context
  reviews, the review gate in CI (REQ-011), the gate ledger (REQ-012), this routine (REQ-013).
