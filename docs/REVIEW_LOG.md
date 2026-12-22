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
