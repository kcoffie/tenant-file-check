# Build log: what broke, what the gates caught

Kept as we go, so "what broke" is a record, not a memory. Which gate caught each defect, and
which should have, is scored in [`LEDGER.md`](LEDGER.md).

## What broke
| # | What happened | Caught by | Fix |
|---|---|---|---|
| 1 | Rule tests written before the rules existed sat untracked; the pre-commit hook ran them and blocked an unrelated commit | pre-commit hook | Set them aside for that commit; they land with the rules |
| 2 | A hand mutation (sed with parentheses in the pattern) silently didn't apply, so the "surviving mutant" was fake | reading the result, not trusting it | Re-ran with an exact string replace; both mutants killed. A mutation tool would have caught this |
| 3 | GitHub Pages' first build was cancelled by the next push | Pages status check | Normal; the next build deployed |
| 4 | Hand-editing `rules.py` left a stray line and a 3-space indent | pytest collection error, before any commit | Fixed the lines; 42 of 42 pass |
| 5 | `gh` on this machine resolves to another tool, so opening the PR failed | the command's error | Call the GitHub CLI by its full path |
| 6 | **The reviewer ran after PRs #10 and #11 were merged, not before they were opened.** Two citation bugs reached main; the first turned both planted defects into "Met" (see `REVIEW_LOG.md`) | the owner, who asked why the review came after the merge; the reviewer found the bugs, late | Fixed in #12. The rule now says *before the PR is opened*, and CI enforces it: a branch fails until `REVIEW_LOG.md` records an approving review with no must (REQ-011) |
| 7 | Review-gate mutant "ignore the verdict" survived the first tests (#13) | hand mutation | Added a test: changes-requested with must 0 still fails |
| 8 | A comment line over 100 characters (#13) | pre-commit hook (ruff) | Shortened it |
| 9 | Session-check mutant "always exit 0" survived (#8): the same gap as #7, a recorded lesson not applied | hand mutation | Added an exit-code test |
| 10 | The session 1 handoff said seven merged branches remained on origin; only #10's did. Likely counted from stale local tracking refs. It passed Review 10 and reached main (#17) | checking each branch against GitHub before deleting | Handoff corrected; count branches with `git ls-remote --heads origin` |
| 11 | The escape total was too low: a ledger row introduced in #14 and fixed in #15 was labelled "before PR", and the sentence counting late escapes was typed by hand | reviewer (Review 11) | Row relabelled; two tests now tie "open for" to the introduced and fixed columns and compute the sentence |
| 12 | The escape total was still too low: two more rows were labelled "before PR" though the defect was on main, and the new test misread rows that named a branch or an issue | reviewer (Review 12) | Rows relabelled; an escape must now name the PR that introduced it, or the test fails |
| 13 | The builder's check of the "before PR" rows against git missed one: an unescaped pipe in `REVIEW_LOG.md` was on main from #13 | reviewer (Review 13), who checked all 52 rows | Row relabelled and totals recounted. No test can catch a row whose two PR cells are wrong together |

## Mutation checks (tests seen failing)
| Code | Mutation | Tests that went red |
|---|---|---|
| `rules.py` | not written yet: all 12 rule tests ran red before the rules existed | 12 of 12 |
| `citations.py` | skip the "line is inside the cited document" check | `test_line_in_the_other_document_fails` |
| `citations.py` | skip the "value is on the cited line" check | `test_value_not_on_cited_line_fails`, `test_invented_value_fails` |

## Reviewer catches
See `docs/REVIEW_LOG.md` (after the fresh-context review).
