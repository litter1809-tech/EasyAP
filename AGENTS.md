# Project Agent Guidelines

- **Startup:** Read `C:\Users\tegan\OneDrive\Escritorio\Vault\AGENTS.md` and the top 15 lines of `C:\Users\tegan\OneDrive\Escritorio\Vault\00-System\Session-Ledger.md`.
- **Search first:** Query `qmd` MCP before editing Supabase schemas, AP score formulas, or 6-DOF conventions.
- **Bug fixes:** Check `C:\Users\tegan\OneDrive\Escritorio\Vault\01-Projects\Build-Logs-and-Fixes.md` before fixing recurring bugs.
- **Rules:** Enforce `00-System/skills/clean-code.md`, `plan-before-diff.md`, and Caveman style (ultra-terse, exact diffs).
- **Review:** End major changes with a 3-bullet `Ponytail:` critique (Risk, Optimization, Backlog Idea).
- After code changes or handoff, prepend a 1-line entry to C:\Users\tegan\OneDrive\Escritorio\Vault\00-System\Session-Ledger.md (keep <=10 entries).
- **Second brain:** after meaningful work, proactively run the `obsidian-save` skill at `C:\Users\tegan\OneDrive\Escritorio\Vault\.agents\skills\obsidian-save\SKILL.md` (vault root = `OBSIDIAN_VAULT_PATH`) and use `obsidian-find` before answering from memory. Do not wait to be asked.

## Anti-Hallucination & Verification Contract
- **Cite code:** every claim about code cites `file:line` (e.g. `scoring.py:86`).
- **Verify APIs:** for any third-party API, parameter, or version, use Context7 (`use context7`) or read the installed package. Never invent an API.
- **Read before write:** never claim a file, function, table, or column exists without reading it. Schema truth is `supabase/migrations/20261211172108_easyap_wave1.sql`.
- **Search before answer:** use `qmd` collection `easyap` and `rg`; do not answer from memory.
- **Verify before done:** run `scripts/verify.ps1` (ruff + pytest + compileall). Do not say "done" unless it prints `VERIFY OK`; show the output.
- **Unknown is allowed:** say "unknown" and investigate; never guess.
- **No silent test edits:** never weaken, skip, or delete a test to make the gate pass.
- **Review:** for non-trivial diffs, use the `reviewer` subagent; treat `BLOCK` as a stop.
