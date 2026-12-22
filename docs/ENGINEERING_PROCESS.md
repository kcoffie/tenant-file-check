# Engineering process

One person directs AI agents; the agents are the engineering team. A team works because the
reviewer didn't write the code, checks happen at fixed moments, and rules are enforced by
machines wherever they can be. Each role below is a **gate**: when it fires, how, and what it blocks.

**What a machine enforces:** `scripts/gate.sh` (pre-commit hook, and CI's `gates` check, which
main requires), and since 12-22 that every branch has a recorded review with no `must`
(CI step *review recorded*, REQ-011). **What is a checklist step:** the design review and the
owner's merge.

**Known gaps, stated rather than hidden:** the owner can override CI as repo admin; the review
summary is pasted by the builder, so CI proves a review is *recorded*, not who ran it; and an
approval is tied to the branch name, not the commit, so code pushed after approval isn't
re-checked by CI, and a new branch reusing an old approved name inherits that approval. The fix for the last one is a `commit:` line in the summary that CI compares
with the diff.

## The order of work
1. **Requirement.** A row in `docs/REQUIREMENTS.md` with an acceptance criterion.
2. **Design note** (only for a new data source, model, document type or rule). Half a page:
   problem, options, choice and why, what breaks, how we'll know it's working, in
   `docs/design/NNN-name.md`. The `architect` agent (`.claude/agents/architect.md`) challenges it in
   a fresh context **before code**; its risks and verdict are appended to the note.
3. **Tests first.** Written from the requirement, tagged `@pytest.mark.req`, and **seen failing**.
4. **Code** until `./scripts/gate.sh` is green.
5. **Review.** The `reviewer` agent (`.claude/agents/reviewer.md`) reviews the branch in a fresh
   context **before the PR is opened**. Any `must` finding is fixed (test first) and the reviewer
   runs again. Findings and the `REVIEW-SUMMARY` block go in `docs/REVIEW_LOG.md`; CI fails the
   branch until its latest summary says `approve` with `must: 0`.
6. **PR**, CI green, then the owner says merge. Agents never merge on their own.

## Gates
| Role | When | How | Blocks |
|---|---|---|---|
| Architect | Before code, for a new data source, model, document type or rule | Design note, then the `architect` agent | Expensive-to-undo choices; a feature that can fail silently |
| Tester | Every change | Tests from the requirement, each seen failing; traceability test ties every test to a REQ | Tests that pass no matter what |
| Gates | Every commit (once `core.hooksPath` is set) and every push | `scripts/gate.sh`: ruff, mypy strict, pytest incl. eval gate; pre-commit hook and CI | Lint, type and logic regressions |
| Reviewer | Before every PR is opened | `reviewer` agent in three passes: correctness, then a separate test audit with mutations, then docs vs code and secrets; ends with a `REVIEW-SUMMARY` that CI checks | Bugs the builder can't see in its own work |
| Owner | Merge, rules, anything outward-facing | The owner reads the PR and says merge; owns `src/tfc/rules.py` | Changes the owner hasn't read reaching main |

## Measuring the gates
Every defect gets a row in `docs/LEDGER.md` in the same session: the gate that caught it, the gate
that should have, and how long it was open. The scorecard shows which gate is weak; anything
`on main` is a gate failure to explain.

## Rules for tests
1. Expected values come from the requirement or the data, never pasted from output.
2. Every test is seen failing once: break the code, watch it go red, restore.
3. Only the model is faked (`FakeModel`). Tests never call the paid API.
4. Test the misbehaving model too: a model that cites the wrong field or line must never produce "Met".

## When the process slipped
On 12-22 the reviewer ran **after** PRs #10 and #11 were merged, not before they were opened.
It found two citation bugs, the first of which turned both planted defects into "Met"; they sat on
main until PR #12. That is why step 5 says *before the PR is opened*. Writing that rule down was not
enough: the next review pointed out it was still memory, so CI now enforces it (REQ-011). The design-note step was skipped
for this two-hour slice on purpose: there was one data source and one model, and the spec was
the design.
