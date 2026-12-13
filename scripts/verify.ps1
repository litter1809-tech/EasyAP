$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Output "== ruff =="
py -3 -m ruff check .
if ($LASTEXITCODE -ne 0) { Write-Output "VERIFY FAILED: ruff"; exit 1 }

Write-Output "== pytest =="
py -3 -m pytest -q
if ($LASTEXITCODE -ne 0) { Write-Output "VERIFY FAILED: pytest"; exit 1 }

Write-Output "== compileall =="
py -3 -m compileall -q app.py formatting.py scoring.py supabase_client.py ui_theme.py pages
if ($LASTEXITCODE -ne 0) { Write-Output "VERIFY FAILED: compileall"; exit 1 }

Write-Output "VERIFY OK"
