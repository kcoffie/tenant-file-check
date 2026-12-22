#!/usr/bin/env bash
# The gates. Same script locally (pre-commit hook) and in CI.
set -euo pipefail
echo "== ruff check";  uv run ruff check .
echo "== ruff format"; uv run ruff format --check .
echo "== mypy";        uv run mypy
echo "== pytest";      uv run pytest -q
echo "== all gates green"
