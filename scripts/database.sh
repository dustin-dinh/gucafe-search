#!/usr/bin/env sh
set -eu

ACTION="${1:-}"
case "$ACTION" in
  check|migrate|seed|smoke-test) ;;
  *)
    echo "Usage: ./scripts/database.sh check|migrate|seed|smoke-test" >&2
    exit 2
    ;;
esac

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
exec "$ROOT/backend/.venv/bin/python" \
  "$ROOT/backend/scripts/manage_database.py" "$ACTION"
