#!/bin/sh
# Local-only demonstration container; all data on its ephemeral disk (NOT production storage).
set -e
python -m uvicorn server.external:app --host 127.0.0.1 --port 8011 &
sleep 2
exec python -m uvicorn server.app:app --host 127.0.0.1 --port "${PORT:-8080}"
