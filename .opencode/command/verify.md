---
description: Run the EasyAP verification gate (ruff + pytest + compileall)
---
Run the EasyAP verification gate and show the full output.

PowerShell:
`powershell -NoProfile -ExecutionPolicy Bypass -File scripts/verify.ps1`

Git Bash:
`bash scripts/verify.sh`

Rules:
- Do not claim the task is done unless it prints `VERIFY OK`.
- If a step fails, report the failing command and the exact error output.
- Never silence, skip, or weaken a failing test to make the gate pass.
