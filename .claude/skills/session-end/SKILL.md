---
name: session-end
description: End a tenant-file-check working session the same way every time. Use when the user types /session-end or asks to wrap up or hand off.
---

# Session end (#8, REQ-013)

1. **Close the work.** Every green chunk is committed (`type: description (#issue)`, no AI
   attribution) and pushed on its branch. A PR is ready only when the `reviewer` agent approved it
   and its `REVIEW-SUMMARY` is in `docs/REVIEW_LOG.md`. Merge only when the owner says so.
2. **Ledger.** Every defect found this session has a row in `docs/LEDGER.md` (caught by, should
   have been caught by, open for), and the scorecard on the README is updated; the ledger tests
   recompute both.
3. **Handoff.** Rewrite `docs/HANDOFF.md`: `Last updated: <today, Pacific>`, the state (main's
   commit, test count, open PRs and why), what runs / what broke / the numbers, and a
   `## Next session` section with numbered steps in priority order, each saying what "done" means.
4. Commit and push the handoff (on a branch, through review like any change).
5. **Last:** run `./scripts/session_end.sh`. It lists uncommitted or unpushed work, red gates and
   a handoff not dated today or without next steps. Fix and re-run until it exits 0, or tell the
   owner what stays open and why.
6. Give the owner the next prompt: `/session-start` plus anything the handoff can't know.
