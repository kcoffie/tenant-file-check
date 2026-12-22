#!/usr/bin/env bash
# Start a session the same way every time (REQ-013). Read-only apart from `git pull` on a clean main.
set -uo pipefail
cd "$(dirname "$0")/.."
GH=/opt/homebrew/bin/gh
fails=0

branch=$(git branch --show-current)
echo "== branch: $branch"
if [[ "$branch" == "main" && -z "$(git status --porcelain)" ]]; then
  git pull -q --ff-only && echo "pulled main: $(git log --oneline -1)"
else
  echo "not pulling (not on a clean main)"; git status --short
fi

echo "== gates"
if ./scripts/gate.sh >/tmp/tfc-gate.log 2>&1; then
  grep -E "passed" /tmp/tfc-gate.log | tail -1
else
  echo "FAIL: gates are red, see /tmp/tfc-gate.log"; fails=1
fi

if [[ "$branch" != "main" ]]; then
  echo "== review gate for $branch"
  uv run python -m tfc.review_gate "$branch" || echo "(expected until the reviewer has approved this branch)"
fi

echo "== CI on main"
$GH run list --branch main --limit 1 --json conclusion,displayTitle -q '.[0]|"\(.conclusion): \(.displayTitle)"'
echo "== open PRs"
$GH pr list --json number,title -q '.[]|"#\(.number) \(.title)"'
echo "== open issues"
$GH issue list --json number,title -q '.[]|"#\(.number) \(.title)"'

echo "== handoff: next session"
uv run python -m tfc.session next
exit $fails
