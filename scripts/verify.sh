#!/usr/bin/env bash
# EasyAP verification gate: ruff + pytest + compileall
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
PY="${PYTHON:-py -3}"

echo "== ruff =="
$PY -m ruff check . || { echo "VERIFY FAILED: ruff"; exit 1; }

echo "== pytest =="
$PY -m pytest -q || { echo "VERIFY FAILED: pytest"; exit 1; }

echo "== compileall =="
$PY -m compileall -q app.py formatting.py scoring.py supabase_client.py ui_theme.py pages || { echo "VERIFY FAILED: compileall"; exit 1; }

echo "VERIFY OK"
