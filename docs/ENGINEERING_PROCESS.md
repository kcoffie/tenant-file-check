# Engineering process

One person directs AI agents; the agents are the engineering team. A team works because the
reviewer didn't write the code, checks happen at fixed moments, and rules are enforced by
machines, not memory. Each role below is a **gate**: when it fires, how, and what it blocks.

## The order of work
1. **Requirement.** A row in `docs/REQUIREMENTS.md` with an acceptance criterion.
2. **Design note** (only for a new data source, model, document type or rule). Half a page:
   problem, options, choice and why, what breaks, how we'll know it's working. The `architect`
   agent (`.claude/agents/architect.md`) challenges it in a fresh context **before code**.
3. **Tests first.** Written from the requirement, tagged `@pytest.mark.req`, and **seen failing**.
4. **Code** until `./scripts/gate.sh` is green.
5. **Review.** The `reviewer` agent (`.claude/agents/reviewer.md`) reviews the branch in a fresh
   context **before the PR is opened**. Any `must` finding is fixed (test first) and the reviewer
   runs again. Findings go in `docs/REVIEW_LOG.md`.
6. **PR**, CI green, then the owner says merge. Agents never merge on their own.

## Gates
| Role | When | How | Blocks |
|---|---|---|---|
| Architect | Before code, for a new data source, model, document type or rule | Design note, then the `architect` agent | Expensive-to-undo choices; a feature that can fail silently |
| Tester | Every change | Tests from the requirement, each seen failing; traceability test ties every test to a REQ | Tests that pass no matter what |
| Gates | Every commit and every push | `scripts/gate.sh`: ruff, mypy strict, pytest incl. eval gate; pre-commit hook and CI | Lint, type and logic regressions |
| Reviewer | Before every PR is opened | `reviewer` agent: correctness, then a separate test audit with mutations, then docs vs code and secrets; ends with must / should / nit | Bugs the builder can't see in its own work |
| Owner | Merge, rules, anything outward-facing | The owner reads the PR and says merge; owns `src/tfc/rules.py` | Unreviewed changes reaching main |

## Rules for tests
1. Expected values come from the requirement or the data, never pasted from output.
2. Every test is seen failing once: break the code, watch it go red, restore.
3. Only the model is faked (`FakeModel`). Tests never call the paid API.
4. Test the misbehaving model too: a model that cites the wrong field or line must never produce "Met".

## When the process slipped
On 12-22 the reviewer ran **after** PRs #10 and #11 were merged, not before they were opened.
It found two citation bugs that turned both planted defects into "Met"; they sat on main until
PR #12. That is why step 5 says *before the PR is opened*. The design-note step was skipped
for this two-hour slice on purpose: there was one data source and one model, and the spec was
the design.
