#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p artifacts
DB=$(mktemp -d)/qualitylab.sqlite3
python -m app.server --db "$DB" --port "${PORT:-8765}" > artifacts/target.log 2>&1 &
PID=$!
trap 'kill "$PID" 2>/dev/null || true; wait "$PID" 2>/dev/null || true; rm -rf "$(dirname "$DB")"' EXIT
for _ in $(seq 1 50); do
  if curl --silent --fail "http://127.0.0.1:${PORT:-8765}/health" >/dev/null; then
    "$@"; exit $?
  fi
  sleep 0.2
done
cat artifacts/target.log >&2
exit 1
