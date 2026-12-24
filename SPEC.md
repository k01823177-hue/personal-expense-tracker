# SPEC — Personal Expense Tracker
Student: Karthik P, USN 1TD25CS139. Skill Lab: AI Assisted Software Development (1BCSK307), 2026-2027.

Source: HERMES_PLAN.md section 6. Requirement documents: instruction.pdf, problem statement (USN 1TD25CS139, database expenses.db).

## Technology Stack & Setup
- Python (3.14+), Streamlit, FastAPI, SQLite, Virtual Environment, Git (per instruction.pdf).
- Create and activate a virtual environment, then `pip install -r requirements.txt`.
- requirements.txt: fastapi, uvicorn[standard], streamlit, pytest, requests, httpx, aiosqlite, pydantic-settings, slowapi.
- Database file: expenses.db (SQLite, in project root, excluded from GitHub via .gitignore).
- Virtual environment folder `.venv/` excluded from GitHub via .gitignore.

## Git & GitHub
- Repository: public GitHub repo named `personal-expense-tracker`.
- No keys, .env, venv, or teacher input files in GitHub (see .gitignore).
- Commit regularly with meaningful messages, e.g. "Add POST /expenses with amount validation".
- Never fake, pad, or backdate commits.

## Folder layout
```
backend/     main.py, database.py, schemas.py, crud.py, errors.py
frontend/    app.py, api_client.py, ui.py, calc.py, views/
tests/       conftest.py, test_expenses.py, test_validation.py, test_summary.py
docs/        screenshots/ report/
README.md, PROMPT_LOG.md, PROGRESS.md, SPEC.md, requirements.txt, .gitignore
```

## Database — expenses.db
- `PRAGMA foreign_keys=ON` on every connection.
- **categories**: id INTEGER PRIMARY KEY AUTOINCREMENT; name TEXT NOT NULL UNIQUE COLLATE NOCASE (case-insensitive uniqueness enforced at DB level). Seed: Food, Travel, Bills, Shopping, Other.
- **expenses**: id INTEGER PRIMARY KEY AUTOINCREMENT; title TEXT NOT NULL (not blank); category_id INTEGER NOT NULL REFERENCES categories(id); amount REAL NOT NULL CHECK(amount > 0); expense_date TEXT NOT NULL (YYYY-MM-DD); status TEXT NOT NULL DEFAULT 'Planned' CHECK(status IN ('Planned', 'Paid')); recurring INTEGER NOT NULL DEFAULT 0 CHECK(recurring IN (0, 1)); recurrence_type TEXT DEFAULT NULL CHECK(recurrence_type IN ('monthly', NULL)).
- **budgets**: id INTEGER PRIMARY KEY AUTOINCREMENT; category_id INTEGER NOT NULL REFERENCES categories(id); month TEXT NOT NULL; limit_amount REAL NOT NULL CHECK(limit_amount > 0); UNIQUE(category_id, month).
- **receipts**: id INTEGER PRIMARY KEY AUTOINCREMENT; expense_id INTEGER NOT NULL REFERENCES expenses(id) ON DELETE CASCADE; filename TEXT NOT NULL; file_path TEXT NOT NULL; uploaded_at TEXT NOT NULL.
- **user_settings**: key TEXT PRIMARY KEY; value TEXT NOT NULL.

## REST API — FastAPI
Base URL: http://localhost:8000

| Method | Path | Purpose | Status codes |
|--------|------|---------|--------------|
| GET | /health | Server up check | 200 |
| GET | /categories | List categories | 200 |
| POST | /categories | Add category | 201, 422 |
| DELETE | /categories/{id} | Delete category | 204, 404 |
| POST | /expenses | Add expense | 201, 422 |
| GET | /expenses | List expenses; search/filter (text, category, status, date range, amount range) | 200, 422 |
| GET | /expenses/count | Count expenses with filters | 200, 422 |
| GET | /expenses/{id} | One expense record | 200, 404 |
| PUT | /expenses/{id} | Edit expense | 200, 404, 422 |
| DELETE | /expenses/{id} | Delete expense | 204, 404 |
| POST | /expenses/{id}/recurring | Mark expense as recurring | 200, 404, 422 |
| POST | /expenses/recurring/generate | Generate next month's recurring expenses | 200 |
| POST | /expenses/{id}/receipt | Attach receipt file | 201, 422 |
| GET | /expenses/{id}/receipts | List receipts for expense | 200 |
| GET | /receipts/{id}/file | Download receipt file | 200 |
| DELETE | /receipts/{id} | Delete receipt | 204, 404 |
| GET | /summary/status-counts | Count of expenses by status | 200 |
| GET | /summary/monthly-by-category | Monthly totals, Paid and Planned separate | 200 |
| GET | /budgets | List budgets | 200 |
| POST | /budgets | Add budget | 201, 422 |
| PUT | /budgets/{id} | Update budget limit | 200, 404, 422 |
| DELETE | /budgets/{id} | Delete budget | 204, 404 |
| GET | /budgets/{month}/spending | Get spending by category for month | 200 |
| GET | /settings | List all settings | 200 |
| GET | /settings/{key} | Get specific setting | 200, 404 |
| POST | /settings/{key} | Set setting value | 200 |
| DELETE | /settings/{key} | Delete setting | 204, 404 |

### Error body (every error, including 422)
```json
{"error": {"code": "...", "message": "...", "fields": []}}
```

### Validation rules
- Title and category: not blank.
- Amount: a number above 0, at most 2 decimal places.
- Date: real calendar date in YYYY-MM-DD format.
- Status: only "Planned" or "Paid".
- Category must exist (unknown category rejected).
- Recurring status: boolean; recurrence_type: only "monthly".
- Clear error messages for every invalid input.
- Rate limiting applied to all endpoints.

## Frontend — Streamlit
- Calls only the REST API — no direct database access in frontend/.
- Screens: Overview, Charts, Expenses, Add expense, Calculator, Settings.
- Overview: status counts, monthly totals table and chart, budgets vs spending.
- Charts: spending by day, share by category, month-by-month trends.
- Expenses: table view with search/filter, edit and delete (delete with confirmation), search/filter, export/import CSV, receipt attachments.
- Add expense: add a new expense form with recurring option.
- Calculator: built-in calculator with safe math evaluation, can prefill expense amount.
- Settings: currency symbol, date format preferences.
- Dark glass design: modern liquid-glass UI with dark theme.
- Clear messages for errors and for "API is not running".

## Feature-to-implementation traceability (problem statement)
| # | Feature | Endpoint | Screen |
|---|---------|----------|--------|
| 1 | Add a new expense (Title, Category, Amount, Date) | POST /expenses | Add expense |
| 2 | View all records in a table | GET /expenses | Expenses |
| 3 | Edit and delete a record | PUT /expenses/{id}, DELETE /expenses/{id} | Expenses |
| 4 | Search and filter by key field or status | GET /expenses (filters) | Expenses |
| 5 | Track status: Planned, Paid | status column + CHECK constraint | All screens |
| 6 | Summary dashboard with record counts by status | GET /summary/status-counts | Overview |
| 7 | Charts: spending by day, category share, month trends | GET /expenses | Charts |
| 8 | Calculator for quick sums | — | Calculator |
| 9 | Dark glass design | — | All screens |
| 10 | Search/filter with pagination | GET /expenses (filters, offset, limit) | Expenses |
| 11 | CSV import/export | POST /expenses/import, GET /expenses (CSV) | Expenses |
| 12 | Receipt attachments | POST /expenses/{id}/receipt | Expenses |
| 13 | Budget tracking | GET/POST/PUT/DELETE /budgets | Overview |
| 14 | Settings (currency, date format) | GET/POST /settings | Settings |
| Business rule | Amount positive, monthly totals by category | CHECK(amount>0), GET /summary/monthly-by-category | Overview |

## PROMPT_LOG.md (required per instruction.pdf)
- Records every AI-assisted tool and subagent prompt from the first prompt onward.
- Columns: Date | Tool and model | Exact prompt | What it returned | Exact error | Fix | Code before and after.
- Records only what happened; nothing invented.

## Acceptance (T2 done when)
- Spec-reviewer subagent verdict: PASS (compare SPEC.md against instruction.pdf and problem statement requirements; list every gap, extra, wrong behaviour).
