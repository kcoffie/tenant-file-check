# Review log

What the fresh-context reviewer caught, and what we did about it. The reviewer is a separate
agent (`.claude/agents/reviewer.md`) that never saw the build conversation and may not edit
the repo. Every finding below was demonstrated by the reviewer, then reproduced as a failing
test before the fix.

## Review 1: main at 95560ce, 12-22

| # | Severity | Finding | Action |
|---|---|---|---|
| 1 | **bug** | The citation check confirmed *where* a value was, not *which field* it was. A model citing T02's certified income as the verified income, or T04's effective date as the blank signature date, turned **both planted defects into "Met"** with every citation green. | **Fixed.** Each field now has the document and the labelled line it must come from (`FIELDS` in `citations.py`). Tests reproduce both attacks. |
| 2 | **bug** | The value only had to be a substring of the line, so `4,200.00` "verified" against `$34,200.00`, and empty text passed anywhere. | **Fixed.** The value must equal the whole value after the label; empty text fails. |
| 3 | weak test | "A failed citation is never Met" was only tested on the income rule. Disabling the guard for the signature rule left all tests green. | **Fixed.** Tests for bad signature and bad effective-date citations. |
| 4 | weak test | Four branches had no test: unreadable signature date, overall-status precedence, source line on a failed citation, false-alarm counting in the eval. | **Fixed.** One test each. |
| 5 | weak test | REQ-009 didn't validate `docs/results.json`; REQ-007 has no CLI smoke test; REQ-010 only checks `.gitignore` text. | **Partly fixed.** `docs/results.json` is now validated. CLI smoke test and a "`.env` is untracked" check are deferred (the CLI writes into the repo; it needs an output-directory option first). |
| 6 | doc mismatch | README numbers came from run logs that were git-ignored. | **Fixed.** Run logs are committed in `runs/`. |
| 7 | doc mismatch | A fresh clone gets no pre-commit gate: `core.hooksPath` was only set locally. | **Fixed.** Added to "Run it". CI runs the same gates regardless. |
| n1 | nit | Guard docstring said values "parse cleanly"; it only checks citations. | Fixed the docstring. |
| n2 | nit | Document prefix match has no minimum length (`"V"` matches). | Moot for safety: each field now must come from its own expected document. |
| n3 | nit | `parse_money` accepts `NaN`, `1E5`, negatives. | Accepted for now: the value must now match the file's text exactly, so this needs the file itself to contain it. |

**Mutation check after the fixes:** the reviewer's 5 surviving mutants plus 3 new ones on the
citation check (skip the label check, go back to substring match, skip the expected-document
check) were each re-applied; **8 of 8 now turn a test red**.

**Real run after the fixes:** still 2 of 2 planted defects caught, 0 false alarms, no correct
citation rejected by the stricter check.

**Lesson:** 42 green tests and a green eval gate hid a bug that defeated the feature's main
promise. The eval only measured a well-behaved model; the reviewer attacked with a
misbehaving one. Adversarial cases (a model that cites the wrong field) belong in the eval.

## Reviews 2 to 4: branch `docs/process-review-before-pr`, 12-22, before its PR was opened

This branch wrote down the rule "review before the PR opens". It was the first branch reviewed
that way, and it took three rounds.

| Round | Verdict | Findings | Action |
|---|---|---|---|
| 2 | changes-requested (must 1, should 5, nit 2) | **must:** the new process doc said rules are "enforced by machines, not memory", but the review step (the one that slipped) was still memory: main only required the gates check. Shoulds: overstated bug claim; unbacked "reviewed before its PR"; `tfc --fake` writes into the repo; reviewer passes not in the agent; architect had no input or output location. | Added **REQ-011**: a CI step fails any branch without a recorded approving review with must 0. Fixed every should. |
| 3 | changes-requested (must 2, should 3, nit 1) | **must:** a PR from a fork whose branch is named `main` passed the gate via a `main` shortcut. **must:** README said local and CI "green" were the same; CI now has one more step. Should: a mutant making the command always exit 0 survived. Should: docs overstated what CI proves. Should: an approval is tied to the branch name, not the commit, so code pushed after approval passes. | Removed the shortcut; CI skips only pushes to this repo's main. Tested the exit code and the workflow condition. Documented the known gaps (admin override, self-reported summary, approval tied to the branch name). |
| 4 | **approve** (must 0, should 3, nit 2) | Should: the workflow test was a substring check (`\|\| true` or `continue-on-error` would pass it). Should: template said `ref: <branch or PR>`, the gate needs the exact branch. Should: a reused branch name inherits an old approval. Nits: default log path untested; "one check" is really one step. | Fixed the three shoulds and the wording nit after approval (doc wording and a stricter test only). Default log path: left, since a wrong path fails closed on every branch at once. |

**Lesson:** each round found something real in a change meant to *fix* the process. Writing a
rule down was not enough; enforcing it in CI was not enough either until a reviewer attacked
the enforcement.

```
REVIEW-SUMMARY
ref: docs/process-review-before-pr
verdict: approve
must: 0
should: 3
nit: 2
```

## Reviews 5 and 6: branch `docs/gate-ledger`, 12-22, before its PR was opened

| Round | Verdict | Findings | Action |
|---|---|---|---|
| 5 | changes-requested (must 1, should 5, nit 3) | **must:** the first ledger left out 9 logged findings and mixed counting units, so its headline was wrong. Shoulds: a row double-counted the late review and hid that #12 merged unreviewed; the test let typos and prose numbers drift; an unescaped `\|\|` broke a table row on GitHub; "Ref" meant two things; three rows were unsourced. | Rebuilt the ledger one row per finding with Introduced in / Fixed in; the test recomputes the scorecard, the headline and the README copies, and checks every gate and open-for word. |
| 6 | **approve** (must 0, should 4, nit 3) | Shoulds: missing scorecard rows weren't caught; "except two" escapes was wrong (one); two rows rested on inference; the Reviews table wasn't tied to the reviewer rows. Nits: "every defect" wording, a non-PR "introduced in", a documented gap counted as an escape. | Fixed all four shoulds and two nits after approval (tests and wording only). Left: a separate "accepted" open-for value for documented gaps. |

```
REVIEW-SUMMARY
ref: docs/gate-ledger
verdict: approve
must: 0
should: 4
nit: 3
```

## Review 7: branch `feat/8-session-routine`, 12-22, before its PR was opened

| Verdict | Findings | Action |
|---|---|---|
| **approve** (must 0, should 5, nit 3) | Shoulds: nothing tested that `session_end.sh` acts on the check's result; Pacific time and `next` untested, and the exit-code test could flake at midnight; the scorecard's prose numbers were hand-typed and untested; `git pull` and `gh` failures didn't reach the exit code and `gh` was hard-coded; the new ledger row had no `LOG.md` entry and merged rows said "this branch". Nits: a fixed `/tmp` log, a missing "none" and a misleading "no upstream" message, the handoff lacked main's commit and the test count. | Fixed all five shoulds and all three nits after approval; each surviving mutant the reviewer listed is now killed. |

```
REVIEW-SUMMARY
ref: feat/8-session-routine
verdict: approve
must: 0
should: 5
nit: 3
```

## Review 8: branch `docs/how-i-start`, 12-22, before its PR was opened

| Verdict | Findings | Action |
|---|---|---|
| **approve** (must 0, should 1, nit 0) | Should: "the prototype and the product can't drift apart" claimed more than REQ-009 delivers: the test checks shape, not values (the sample's $50 tolerance vs the product's $24), and statuses are plain strings, so a typo would pass. | Reworded to "can't drift apart in *shape*; values are still decisions to align". Typing the statuses is a next-session step in `HANDOFF.md`. |

```
REVIEW-SUMMARY
ref: docs/how-i-start
verdict: approve
must: 0
should: 1
nit: 0
```

## Reviews 9 and 10: branch `docs/handoff-end-of-session-1`, 12-22, before its PR was opened

| Round | Verdict | Findings | Action |
|---|---|---|---|
| 9 | changes-requested (must 1, should 1) | **must:** the handoff said "9 reached main, none since CI started enforcing the review"; the branch-name gap (introduced in #13, still open) is an escape after it, and the README already said "except one". The builder had repeated the wrong line to the owner in chat. Should: "no other branches" was wrong: seven merged branches remain on origin. | Corrected both; the owner was told the corrected interview line. **Correction, session 2:** the count of seven was wrong too; one merged branch (#10's) remained. |
| 10 | **approve** (must 0, should 0, nit 2) | Nits: "only this handoff's PR" before the PR existed; the session record listed Reviews 7 and 8 only. | Fixed both. |

```
REVIEW-SUMMARY
ref: docs/handoff-end-of-session-1
verdict: approve
must: 0
should: 0
nit: 2
```

## Reviews 11 and up: branch `docs/handoff-end-of-session-2`, 12-22, before its PR was opened

| Round | Verdict | Findings | Action |
|---|---|---|---|
| 11 | changes-requested (must 1, should 1, nit 1) | **must:** the escape total was too low: a row introduced in #14 and fixed in #15 was labelled "before PR". Should: nothing tested the "except N" sentence, or that "open for" agrees with the introduced and fixed columns. Nit: "session 2 handoff branch" goes stale at merge. | Fixed all three: row relabelled and totals recounted; two tests added, both seen failing first; the rows now give the exact branch name. |
| 12 | changes-requested (must 1, should 2, nit 2) | **must:** the `tfc --fake` row said introduced in #13, but it was on main from #12, so the escape total was still too low. Shoulds: one row mixed a branch-only defect with one that was on main; the new test counted a branch name or issue number as "before the review gate". Nits: `ENGINEERING_PROCESS.md` still says "two-hour slice"; "four mistakes" was typed by hand. | Fixed the must and both shoulds (test seen failing first), after checking every "before PR" row against git history. Dropped "four". "Two-hour slice" left for the owner, who limited today's wording changes to two. |
| 13 | changes-requested (must 1, should 0, nit 1) | **must:** the unescaped-pipe row said introduced in #14, but the copy in this file was on main from #13; the builder's own check in round 12 missed it. Nit: the ledger legend still allowed "this branch". | Fixed both and recounted. The reviewer checked all 52 rows against git and found only this one wrong. |
| 14 | **approve** (must 0, should 0, nit 0), at 16b6ea8 | None. The reviewer recounted every total from the rows. | Recorded here; no other change after approval. |

```
REVIEW-SUMMARY
ref: docs/handoff-end-of-session-2
verdict: approve
must: 0
should: 0
nit: 0
```
