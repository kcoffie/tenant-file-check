#!/usr/bin/env bash
# Start a session the same way every time (REQ-013). Changes nothing tracked; may `git pull` a clean main.
set -uo pipefail
cd "$(dirname "$0")/.."
GH=${GH:-/opt/homebrew/bin/gh}   # bare `gh` is shadowed on the owner's machine
[[ -x "$GH" ]] || GH=$(command -v gh) || { echo "FAIL: GitHub CLI not found"; exit 1; }
LOG=$(mktemp -t tfc-gate)
fails=0

branch=$(git branch --show-current)
echo "== branch: $branch"
if [[ "$branch" == "main" && -z "$(git status --porcelain)" ]]; then
  if git pull -q --ff-only; then echo "pulled main: $(git log --oneline -1)"; else echo "FAIL: git pull"; fails=1; fi
else
  echo "not pulling (not on a clean main)"; git status --short
fi

echo "== gates"
if ./scripts/gate.sh >$LOG 2>&1; then
  grep -E "passed" $LOG | tail -1
else
  echo "FAIL: gates are red, see $LOG"; fails=1
fi

if [[ "$branch" != "main" ]]; then
  echo "== review gate for $branch"
  uv run python -m tfc.review_gate "$branch" || echo "(expected until the reviewer has approved this branch)"
fi

echo "== CI on main"
$GH run list --branch main --limit 1 --json status,conclusion,displayTitle \
  -q '.[0]|"\(if .conclusion == "" then .status else .conclusion end): \(.displayTitle)"' || { echo "FAIL: gh"; fails=1; }
echo "== open PRs"
$GH pr list --json number,title -q '.[]|"#\(.number) \(.title)"' || { echo "FAIL: gh"; fails=1; }
echo "== open issues"
$GH issue list --json number,title -q '.[]|"#\(.number) \(.title)"' || { echo "FAIL: gh"; fails=1; }

echo "== handoff: next session"
uv run python -m tfc.session next
exit $fails
