#!/usr/bin/env bash
# Confirm nothing is left behind (REQ-013). Writes nothing; exits 1 if anything is open.
set -uo pipefail
cd "$(dirname "$0")/.."
GH=/opt/homebrew/bin/gh
fails=0

echo "== uncommitted"
if [[ -n "$(git status --porcelain)" ]]; then git status --short; fails=1; else echo "none"; fi

echo "== unpushed"
for b in $(git for-each-ref --format='%(refname:short)' refs/heads); do
  up=$(git rev-parse --abbrev-ref "$b@{upstream}" 2>/dev/null) || { echo "FAIL: $b has no upstream"; fails=1; continue; }
  n=$(git rev-list --count "$up..$b")
  [[ "$n" != "0" ]] && { echo "FAIL: $b is $n commit(s) ahead of $up"; fails=1; }
done
[[ $fails == 0 ]] && echo "none"

echo "== gates"
./scripts/gate.sh >/tmp/tfc-gate.log 2>&1 && echo "green" || { echo "FAIL: gates red, see /tmp/tfc-gate.log"; fails=1; }

echo "== handoff"
uv run python -m tfc.session check && echo "current" || fails=1

echo "== open PRs (write them into the handoff)"
$GH pr list --json number,title -q '.[]|"#\(.number) \(.title)"'
exit $fails
