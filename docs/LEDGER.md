# Gate ledger: which gate caught each defect, and which should have

Purpose: measure whether the gates do their jobs. For every defect, record the gate that caught
it and the gate that *should* have caught it earlier. If the reviewer keeps catching what a test
should have, the tests are the weak gate; if `build` should have caught it, the builder
wrote something it should have checked. Anything that reached main is a gate failure.

**Counting unit:** one row per defect: each logged must or should finding from a review
(`REVIEW_LOG.md`), and each break caught while building (`LOG.md`). Nits and environment
problems are not counted. `tests/test_ledger.py` recomputes the scorecard table and the headline
from the rows, and checks every row's gate and "open for" words.

**Gates:** `reviewer`, `owner`, `hook`, `build`, `test`, `mutation`, `architect`, `CI`, `runtime`
(hook: pre-commit `gate.sh`; build: noticed while building; mutation: code broken on purpose to see
a test fail; runtime: the citation check on a real run). `—` means the gate that caught it was
the right one.
**Open for:** `before commit`, `before PR`, `on main` (escaped, since fixed), `on main (open)`.
**Introduced in / Fixed in:** the PR (or commit, or the exact branch name until it has a PR).

## Scorecard
| Gate | Caught | Should have caught |
|---|---|---|
| reviewer | 45 | 1 |
| owner | 1 | 0 |
| hook | 2 | 0 |
| build | 2 | 26 |
| test | 1 | 19 |
| mutation | 2 | 1 |
| architect | 0 | 2 |
| CI | 0 | 1 |
| runtime | 0 | 0 |
| **Escaped to main** | **19** | |

**Headline:** the reviewer caught 45 of 53; 19 of 53 should have been caught by a test; 19 reached main.

**What it says (12-22):** About half the findings (26 of 53) should never have been written: mostly docs and claims that
said more than the code did, which the building agent should have checked. Tests missed 19 they
should have caught, and the code bugs that mattered were all test gaps: the tests were written for
a model that behaves, not one that cites the wrong field. Of the 19 escapes
to main, 9 were introduced before CI required a recorded review (REQ-011, #13) and 10 in #13 or
later: the branch-name gap, documented and still open, and mistakes in the ledger, its tests,
the review log and the session 1 handoff, since fixed.

## Defects
| Found | Introduced in | Fixed in | What | Caught by | Should have been caught by | Open for |
|---|---|---|---|---|---|---|
| 12-22 | f7c324f (no PR) | #11 | Rule tests written first sat untracked and blocked an unrelated commit | hook | — | before commit |
| 12-22 | #10 | #10 | A hand mutation (sed) silently didn't apply, so a "surviving mutant" was fake | build | mutation (a tool, not hand edits) | before commit |
| 12-22 | #11 | #11 | A stray line and a 3-space indent while hand-editing `rules.py` | test | — | before commit |
| 12-22 | #10 | #12 | Citation check confirmed *where* a value was, not *which field*: both planted defects could come out "Met" | reviewer | test (a misbehaving model in the eval) | on main |
| 12-22 | #10 | #12 | Citation check accepted a substring: a truncated amount "verified" | reviewer | test | on main |
| 12-22 | #11 | #12 | "A failed citation is never Met" was tested on the income rule only | reviewer (mutation) | test | on main |
| 12-22 | #11 | #12 | Four untested branches: unreadable date, precedence, source line, false alarms | reviewer (mutation) | test | on main |
| 12-22 | #11 | #12 (partly) | REQ-007, 009, 010 tests don't prove their acceptance; CLI smoke test and `.env`-untracked check still deferred | reviewer | test | on main (open) |
| 12-22 | #11 | #12 | README numbers came from git-ignored run logs | reviewer | build | on main |
| 12-22 | f7c324f (no PR) | #12 | A fresh clone had no pre-commit gate (`core.hooksPath` only set locally) | reviewer | build | on main |
| 12-22 | #10, #11, #12 | #13 | PRs #10 and #11 were reviewed only after merge, and #12 merged with no review at all | owner | CI (REQ-011 didn't exist yet) | on main |
| 12-22 | #13 | #13 | The process doc claimed the review step was machine-enforced; it wasn't | reviewer | architect | before PR |
| 12-22 | #13 | #13 | The process doc overstated what the citation bugs did | reviewer | build | before PR |
| 12-22 | #13 | #13 | The log claimed "reviewed before its PR" before any review had run | reviewer | build | before PR |
| 12-22 | #12 | #13 | The reviewer was allowed `tfc --fake`, which writes into the repo | reviewer | build | on main |
| 12-22 | #13 | #13 | The process doc described reviewer passes the agent didn't have | reviewer | build | before PR |
| 12-22 | #13 | #13 | The architect agent had no input or output location and no read-only rule | reviewer | build | before PR |
| 12-22 | #13 | #13 | A fork PR from a branch named `main` bypassed the review gate | reviewer | test | before PR |
| 12-22 | #13 | #13 | README said local and CI "green" were the same after CI gained a step | reviewer | build | before PR |
| 12-22 | #13 | #13 | The review gate's exit code was untested (mutant: always exit 0) | reviewer (mutation) | test | before PR |
| 12-22 | #13 | #13 | Docs overstated what CI proves (it blocks the merge, not the PR; the summary is self-reported) | reviewer | build | before PR |
| 12-22 | #13 | not fixed | An approval is tied to the branch name, not the commit: code pushed after approval isn't re-checked (documented gap) | reviewer | architect | on main (open) |
| 12-22 | #13 | #13 | The workflow test was a substring check (`\|\| true` would pass it) | reviewer | test | before PR |
| 12-22 | #13 | #13 | The reviewer template said `ref: <branch or PR>`; the gate needs the exact branch | reviewer | build | before PR |
| 12-22 | #13 | #13 | A reused branch name inherits an old approval; the known-gaps text didn't say so | reviewer | build | before PR |
| 12-22 | #13 | #13 | Review gate mutant: ignoring the verdict survived | mutation | test | before commit |
| 12-22 | #13 | #13 | A comment line over 100 characters | hook | — | before commit |
| 12-22 | #14 | #14 | The first ledger left out 9 logged findings and mixed counting units | reviewer | build | before PR |
| 12-22 | #14 | #14 | The first ledger double-counted the late review and hid #12's unreviewed merge | reviewer | build | before PR |
| 12-22 | #14 | #14 | The ledger test let "open for" typos, prose numbers and README numbers drift | reviewer (mutation) | test | before PR |
| 12-22 | #13 | #14 | An unescaped `\|\|` split a table cell as GitHub renders it (the copy in `REVIEW_LOG.md` was on main; the ledger's own copy never was) | reviewer | build | on main |
| 12-22 | #14 | #14 | "Ref" meant the PR that introduced a defect in some rows and the fix in others | reviewer | build | before PR |
| 12-22 | #14 | #14 | Three rows had no record anywhere in the repo | reviewer | build | before PR |
| 12-22 | #14 | #14 | The ledger test checked only the scorecard rows present: a deleted gate row or Escaped row passed | reviewer (mutation) | test | before PR |
| 12-22 | #14 | #14 | "Every escape predates REQ-011 except two" was wrong: only one is after it | reviewer | build | before PR |
| 12-22 | #14 | #14 | Two ledger rows rested on inference, not on the logs | reviewer | build | before PR |
| 12-22 | #14 | #14 | The Reviews table was not tied to the reviewer rows (a wrong must count passed) | reviewer (mutation) | test | before PR |
| 12-22 | #15 | #15 | Session-check mutant "always exit 0" survived: the same gap Review 3 found in the review gate, repeated | mutation | test (a recorded lesson, not applied) | before commit |
| 12-22 | #15 | #15 | Nothing tested that `session_end.sh` acts on the handoff check's result | reviewer (mutation) | test | before PR |
| 12-22 | #15 | #15 | Pacific time and the `next` output were untested; the exit-code test could flake at midnight | reviewer (mutation) | test | before PR |
| 12-22 | #14 | #15 | The scorecard's prose numbers were typed by hand and untested | reviewer (mutation) | test | on main |
| 12-22 | #15 | #15 | `git pull` and `gh` failures didn't reach the scripts' exit code; `gh` path hard-coded | reviewer | build | before PR |
| 12-22 | #14 | #15 | Merged rows still said "this branch" (on main from #14 to #15); the same finding also covered a new row with no `LOG.md` entry, on the #15 branch only | reviewer | build | on main |
| 12-22 | #16 | #16 | README claimed prototype and product "can't drift apart"; the test checks shape, not values (tolerance $50 vs $24) | reviewer | build | before PR |
| 12-22 | #17 | #17 | The handoff (and the builder's chat summaries) said "none since CI enforced the review"; one escape, the branch-name gap, came after | reviewer | build | before PR |
| 12-22 | #17 | #17 | The handoff said "no other branches"; merged branches remained on origin (the count given, seven, was itself wrong: next row) | reviewer | build | before PR |
| 12-22 | #17 | docs/handoff-end-of-session-2 | The corrected handoff said seven merged branches remained on origin; GitHub shows one did, the rest were deleted at merge | build | reviewer (it approved the count) | on main |
| 12-22 | #15 | docs/handoff-end-of-session-2 | The #14 row fixed in #15 was labelled "before PR" though it was on main in between, so the escape total was too low | reviewer | test | on main |
| 12-22 | #14 | docs/handoff-end-of-session-2 | The "every escape predates REQ-011 except N" sentence was typed by hand and untested | reviewer (mutation) | test | on main |
| 12-22 | #14 | docs/handoff-end-of-session-2 | The `tfc --fake` row said introduced in #13, before PR; git shows it was on main from #12 | reviewer | build (check git, not memory) | on main |
| 12-22 | #15 | docs/handoff-end-of-session-2 | One row mixed a branch-only defect with one that was on main, scored "before PR" | reviewer | build | on main |
| 12-22 | docs/handoff-end-of-session-2 | docs/handoff-end-of-session-2 | The new late-escape test read an issue number or branch name as "before the review gate" | reviewer (mutation) | test | before PR |
| 12-22 | #14 | docs/handoff-end-of-session-2 | The unescaped-pipe row said introduced in #14, before PR; one copy was on main from #13 | reviewer | build (check git, not memory) | on main |

## Reviews
| Date | Ref | Verdict | Must | Should | Nit |
|---|---|---|---|---|---|
| 12-22 | Review 1: main at 95560ce (after merge) | changes-requested | 2 | 5 | 3 |
| 12-22 | Review 2: docs/process-review-before-pr | changes-requested | 1 | 5 | 2 |
| 12-22 | Review 3: docs/process-review-before-pr | changes-requested | 2 | 3 | 1 |
| 12-22 | Review 4: docs/process-review-before-pr | approve | 0 | 3 | 2 |
| 12-22 | Review 5: docs/gate-ledger | changes-requested | 1 | 5 | 3 |
| 12-22 | Review 6: docs/gate-ledger | approve | 0 | 4 | 3 |
| 12-22 | Review 7: feat/8-session-routine | approve | 0 | 5 | 3 |
| 12-22 | Review 8: docs/how-i-start | approve | 0 | 1 | 0 |
| 12-22 | Review 9: docs/handoff-end-of-session-1 | changes-requested | 1 | 1 | 0 |
| 12-22 | Review 10: docs/handoff-end-of-session-1 | approve | 0 | 0 | 2 |
| 12-22 | Review 11: docs/handoff-end-of-session-2 | changes-requested | 1 | 1 | 1 |
| 12-22 | Review 12: docs/handoff-end-of-session-2 | changes-requested | 1 | 2 | 2 |
| 12-22 | Review 13: docs/handoff-end-of-session-2 | changes-requested | 1 | 0 | 1 |
| 12-22 | Review 14: docs/handoff-end-of-session-2 | approve | 0 | 0 | 0 |
