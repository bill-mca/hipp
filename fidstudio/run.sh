#!/usr/bin/env bash
# Launch Fiducial Studio: FastAPI backend (:8000) + Vite dev server (:5173).
# Run from the repo root inside the HIPP venv:  ./fidstudio/run.sh
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

PY="${PYTHON:-.venv/bin/python}"
if [ ! -x "$PY" ]; then echo "no venv python at $PY (set PYTHON=...)" >&2; exit 1; fi

# install frontend deps on first run
if [ ! -d fidstudio/frontend/node_modules ]; then
  echo "installing frontend deps…"
  (cd fidstudio/frontend && npm install)
fi

echo "backend  -> http://localhost:8000"
echo "frontend -> http://localhost:5173"

# roots default to ~/hap-frames; override with FIDSTUDIO_ROOTS=/path1:/path2
"$PY" -m uvicorn fidstudio.backend.main:app --port 8000 --reload &
BACK=$!
trap 'kill $BACK 2>/dev/null || true' EXIT

(cd fidstudio/frontend && npm run dev)
