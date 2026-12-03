#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
if [ ! -d .venv ]; then python3 -m venv .venv; .venv/bin/pip install -r requirements-dev.txt; fi
[ -f .env ] || cp .env.example .env
.venv/bin/python -m uvicorn server.external:app --host 127.0.0.1 --port 8011 &
PID=$!
trap 'kill $PID 2>/dev/null || true' EXIT
sleep 1
.venv/bin/python -m uvicorn server.app:app --host 127.0.0.1 --port 8000
