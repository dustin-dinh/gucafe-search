#!/usr/bin/env sh
set -eu

FRONTEND_URL="${FRONTEND_URL:-${1:-}}"
BACKEND_URL="${BACKEND_URL:-${2:-}}"
KNOWN_SLUG="${KNOWN_SLUG:-goc-nho-uit}"

if [ -z "$FRONTEND_URL" ] || [ -z "$BACKEND_URL" ]; then
  echo "FRONTEND_URL and BACKEND_URL are required." >&2
  exit 2
fi

FRONTEND_URL="${FRONTEND_URL%/}"
BACKEND_URL="${BACKEND_URL%/}"

attempt=1
until curl -fsS --max-time 20 "$BACKEND_URL/health" >/dev/null; do
  if [ "$attempt" -ge 6 ]; then
    echo "FAIL backend /health" >&2
    exit 1
  fi
  echo "WAIT backend cold start ($attempt/6)"
  attempt=$((attempt + 1))
  sleep 5
done
echo "PASS backend /health"

check() {
  label="$1"
  url="$2"
  curl -fsS --max-time 20 "$url" >/dev/null
  echo "PASS $label"
}

check "backend /api/v1/health" "$BACKEND_URL/api/v1/health"
check "backend cafe list" "$BACKEND_URL/api/v1/cafes"
check "backend vibe filter" "$BACKEND_URL/api/v1/cafes?vibes=study"
check "backend cafe detail" "$BACKEND_URL/api/v1/cafes/$KNOWN_SLUG"
check "frontend home" "$FRONTEND_URL/"
check "frontend direct detail route" "$FRONTEND_URL/cafes/$KNOWN_SLUG"

cors_headers="$(curl -fsSI --max-time 20 -X OPTIONS \
  -H "Origin: $FRONTEND_URL" \
  -H "Access-Control-Request-Method: GET" \
  "$BACKEND_URL/api/v1/cafes")"
printf '%s' "$cors_headers" | grep -qi \
  "^access-control-allow-origin: $FRONTEND_URL"
echo "PASS production CORS preflight"
echo "PASS production smoke test"
