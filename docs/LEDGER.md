# Gate ledger: which gate caught each defect, and which should have

Purpose: measure whether the gates do their jobs. For every defect, record the gate that caught
it and the gate that *should* have caught it earlier. If the reviewer keeps catching what a test
should have, the tests are the weak gate. Anything that reached main is a gate failure.
`tests/test_ledger.py` recomputes the scorecard from the rows, so it can't drift.

**Gates:** `hook` (pre-commit `gate.sh`) · `CI` · `test` (tests while building) · `mutation`
(code broken on purpose to see a test fail) · `reviewer` (fresh-context agent) · `architect` ·
`build` (noticed while building) · `owner` · `runtime` (citation check on a real run).
**Open for:** `before commit`, `before PR`, `on main` (escaped), or a duration.

## Scorecard
| Gate | Caught |
|---|---|
| reviewer | 10 |
| hook | 2 |
| build | 2 |
| test | 1 |
| mutation | 1 |
| **Escaped to main** | **4** |

**What it says (12-22):** the reviewer caught 10 of 16, and 7 of those 16 should have been caught
by a test. The tests are the weak gate: they were written for a model that behaves, not one that
cites the wrong field. All 4 escapes happened before the review ran ahead of the PR (REQ-011);
none since.

## Defects
| Found | Ref | What | Caught by | Should have been caught by | Open for |
|---|---|---|---|---|---|
| 12-22 | #11 | Rule tests written first sat untracked and blocked an unrelated commit | hook | (gate working as designed) | before commit |
| 12-22 | #10 | A hand mutation (sed) silently didn't apply, so a "surviving mutant" was fake | build | mutation (a tool, not hand edits) | before commit |
| 12-22 | #11 | A stray line and a 3-space indent while hand-editing `rules.py` | test | (gate working as designed) | before commit |
| 12-22 | #11 | `gh` resolves to another tool on this machine; opening the PR failed | build | (environment) | minutes |
| 12-22 | #12 | Citation check confirmed *where* a value was, not *which field*: both planted defects could come out "Met" | reviewer | test (a misbehaving model in the eval) | on main |
| 12-22 | #12 | Citation check accepted a substring: a truncated amount "verified" | reviewer | test | on main |
| 12-22 | #12 | Five untested branches (signature guard, unreadable date, precedence, source line, false alarms) | reviewer (mutation) | test | on main |
| 12-22 | #12 | README numbers came from git-ignored run logs; a fresh clone had no pre-commit gate | reviewer | build | on main |
| 12-22 | #13 | The reviewer ran after #10 and #11 were merged, not before they were opened | reviewer (late) | CI (REQ-011 didn't exist yet) | 2 PRs |
| 12-22 | #13 | The new process doc claimed the review step was machine-enforced; it wasn't | reviewer | architect | before PR |
| 12-22 | #13 | A fork PR from a branch named `main` bypassed the review gate | reviewer | test | before PR |
| 12-22 | #13 | The review gate's exit code was untested (mutant: always exit 0) | reviewer (mutation) | test | before PR |
| 12-22 | #13 | README said local and CI "green" were the same after CI gained a step | reviewer | build | before PR |
| 12-22 | #13 | The workflow test was a substring check (`|| true` would pass it) | reviewer | test | before PR |
| 12-22 | #13 | Review gate mutant: ignoring the verdict survived | mutation | test | before commit |
| 12-22 | #13 | A comment line over 100 characters | hook | (gate working as designed) | before commit |

## Reviews
| Date | Ref | Verdict | Must | Should | Nit |
|---|---|---|---|---|---|
| 12-22 | main at 95560ce (after merge) | changes-requested | 2 | 5 | 3 |
| 12-22 | docs/process-review-before-pr, round 1 | changes-requested | 1 | 5 | 2 |
| 12-22 | docs/process-review-before-pr, round 2 | changes-requested | 2 | 3 | 1 |
| 12-22 | docs/process-review-before-pr, round 3 | approve | 0 | 3 | 2 |
