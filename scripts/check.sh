#!/usr/bin/env sh
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
(cd "$ROOT/frontend" && npm run lint && npm run typecheck && npm test -- --run && npm run build && npm audit --omit=dev)
(cd "$ROOT/backend" && .venv/bin/python -m pip check && .venv/bin/python -m ruff check . && .venv/bin/python -m ruff format --check . && .venv/bin/python -m pytest)
