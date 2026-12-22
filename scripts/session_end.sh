#!/usr/bin/env bash
# Confirm nothing is left behind (REQ-013). Changes nothing tracked; exits 1 if anything is open.
set -uo pipefail
cd "$(dirname "$0")/.."
GH=${GH:-/opt/homebrew/bin/gh}   # bare `gh` is shadowed on the owner's machine
[[ -x "$GH" ]] || GH=$(command -v gh) || { echo "FAIL: GitHub CLI not found"; exit 1; }
LOG=$(mktemp -t tfc-gate)
fails=0

echo "== uncommitted"
if [[ -n "$(git status --porcelain)" ]]; then git status --short; fails=1; else echo "none"; fi

echo "== unpushed"
before=$fails
for b in $(git for-each-ref --format='%(refname:short)' refs/heads); do
  up=$(git rev-parse --abbrev-ref "$b@{upstream}" 2>/dev/null) || { echo "FAIL: $b has no upstream (not pushed, or its remote branch was deleted after merge)"; fails=1; continue; }
  n=$(git rev-list --count "$up..$b")
  [[ "$n" != "0" ]] && { echo "FAIL: $b is $n commit(s) ahead of $up"; fails=1; }
done
[[ $fails == "$before" ]] && echo "none"

echo "== gates"
./scripts/gate.sh >$LOG 2>&1 && echo "green" || { echo "FAIL: gates red, see $LOG"; fails=1; }

echo "== handoff"
uv run python -m tfc.session check && echo "current" || fails=1

echo "== open PRs (write them into the handoff)"
$GH pr list --json number,title -q '.[]|"#\(.number) \(.title)"' || { echo "FAIL: gh"; fails=1; }
exit $fails
