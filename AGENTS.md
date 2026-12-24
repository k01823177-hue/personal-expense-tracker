# AGENTS.md — Personal Expense Tracker (Karthik P, 1TD25CS139)

## Rule: never use the terminal tool
On this Windows laptop the terminal tool fails with fork errors (memory exhaustion). This rule is for every session and every project.

Use `execute_code` with pure Python only:
- Read/write/edit files: `pathlib.Path(...).read_text()` / `write_text()`, encoding="utf-8"
- Search files: `P.rglob()` and Python string search
- Commands (git, gh, pip, pytest, hermes, powershell): `subprocess.run([...])` without `shell=True`, never bash
- Never call `hermes_tools.terminal`; never use the unbrowse plugin

## Project
Personal Expense Tracker — Streamlit frontend + FastAPI REST API + SQLite (`expenses.db`).
Tables: `categories` (seed: Food, Travel, Bills, Shopping, Other), `expenses` (status Planned/Paid default Planned, amount > 0).
API: GET /health; GET/POST /categories; POST /expenses; GET /expenses (search/filter); GET/PUT/DELETE /expenses/{id}; GET /summary/status-counts; GET /summary/monthly-by-category.
Error body: {"error": {"code": "...", "message": "...", "fields": []}}

Keep the three input docs (instruction.pdf, xlsx, report template) out of GitHub (.gitignore).
