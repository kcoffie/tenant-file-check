---
name: session-start
description: Start a tenant-file-check working session the same way every time. Use when the user types /session-start or asks to start the session.
---

# Session start (#8, REQ-013)

1. Read `CLAUDE.md` and `docs/ENGINEERING_PROCESS.md` if they aren't already in context.
2. Run `./scripts/session_start.sh` from the repo root. It pulls a clean main, runs the gates,
   checks the review gate on a feature branch, shows CI on main, open PRs and issues, and prints
   the handoff's "Next session" steps.
3. Report anything red first: failing gates, red CI on main, a branch whose review isn't
   approved. Don't build on red gates.
4. Read `docs/LEDGER.md`'s scorecard: say which gate is weakest right now.
5. Propose the plan from the handoff's steps and open issues, and confirm the order with the
   owner before building. Work follows `docs/ENGINEERING_PROCESS.md`: tests seen failing first,
   the `reviewer` agent before every PR, the owner merges.
