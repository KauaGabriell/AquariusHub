#!/usr/bin/env bash
set -Eeuo pipefail

repository_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "== Backend quality checks =="
cd "$repository_root/backend"
uv sync --locked --all-groups
uv run ruff check .
uv run ruff format --check .
uv run pytest -q

echo "== Frontend quality checks =="
cd "$repository_root/frontend"
npm ci
npm run check:ci

echo "== PostgreSQL integration checks =="
bash "$repository_root/scripts/run-integration-check.sh"
