# SPEC — Personal Expense Tracker
Student: Karthik P, USN 1TD25CS139. Skill Lab: AI Assisted Software Development (1BCSK307), 2026-2027.

Source: HERMES_PLAN.md section 6. Requirement documents: instruction.pdf, problem statement (USN 1TD25CS139, database expenses.db).

## Technology Stack & Setup
- Python (3.14+), Streamlit, FastAPI, SQLite, Virtual Environment, Git (per instruction.pdf).
- Create and activate a virtual environment, then `pip install -r requirements.txt`.
- requirements.txt: fastapi, uvicorn[standard], streamlit, pytest, requests.
- Database file: expenses.db (SQLite, in project root, excluded from GitHub via .gitignore).
- Virtual environment folder `.venv/` excluded from GitHub via .gitignore.

## Git & GitHub
- Repository: public GitHub repo named `personal-expense-tracker`.
- No keys, .env, venv, or teacher input files in GitHub (see .gitignore).
- Commit regularly with meaningful messages, e.g. "Add POST /expenses with amount validation".
- Never fake, pad, or backdate commits.

## Folder layout
```
backend/     main.py, database.py, schemas.py, crud.py, errors.py, routes/
frontend/    app.py, api_client.py, views/
tests/       conftest.py, test_expenses.py, test_validation.py, test_summary.py
docs/        screenshots/ report/
README.md, PROMPT_LOG.md, PROGRESS.md, SPEC.md, requirements.txt, .gitignore
```
Keep the three teacher input files (instruction.pdf, New_List_Problem_Statements (1).xlsx, AI Skill Lab Report format.docx) out of GitHub (.gitignore).

## Database — expenses.db
- `PRAGMA foreign_keys=ON` on every connection.
- **categories**: id INTEGER PRIMARY KEY AUTOINCREMENT; name TEXT NOT NULL UNIQUE COLLATE NOCASE (case-insensitive uniqueness enforced at DB level). Seed: Food, Travel, Bills, Shopping, Other.
- **expenses**: id INTEGER PRIMARY KEY AUTOINCREMENT; title TEXT NOT NULL (not blank); category_id INTEGER NOT NULL REFERENCES categories(id); amount REAL NOT NULL CHECK(amount > 0); expense_date TEXT NOT NULL (YYYY-MM-DD); status TEXT NOT NULL DEFAULT 'Planned' CHECK(status IN ('Planned', 'Paid')).

## REST API — FastAPI
Base URL: http://localhost:8000

| Method | Path | Purpose | Status codes |
|--------|------|---------|--------------|
| GET | /health | Server up check | 200 |
| GET | /categories | List categories | 200 |
| POST | /categories | Add category | 201, 422 |
| POST | /expenses | Add expense | 201, 422 |
| GET | /expenses | List expenses; search/filter (text, category, status, date range, amount range) | 200, 422 |
| GET | /expenses/{id} | One expense record | 200, 404 |
| PUT | /expenses/{id} | Edit expense | 200, 404, 422 |
| DELETE | /expenses/{id} | Delete expense | 204, 404 |
| GET | /summary/status-counts | Count of expenses by status | 200 |
| GET | /summary/monthly-by-category | Monthly totals, Paid and Planned separate | 200 |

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
- Clear error messages for every invalid input.

## Frontend — Streamlit
- Calls only the REST API — no direct database access in frontend/.
- Screens: Overview, Charts, Expenses, Add expense, Calculator. Search and filter live on the Expenses page.
- Overview: status counts, monthly totals table and chart.
- Charts: spending by day, share by category, month-by-month trends.
- Expenses: table view with search, filters, edit and delete (delete with confirmation).
- Add expense: add a new expense form.
- Calculator: built-in calculator for quick sums.
- Dark glass design: modern liquid-glass UI with dark theme.
- Clear messages for errors and for "API is not running".

## Feature-to-implementation traceability (problem statement)
| # | Feature | Endpoint | Screen |
|---|---------|----------|--------|
| 1 | Add a new expense (Title, Category, Amount, Date) | POST /expenses | Add Expense |
| 2 | View all records in a table | GET /expenses | All Expenses |
| 3 | Edit and delete a record | PUT /expenses/{id}, DELETE /expenses/{id} | All Expenses |
| 4 | Search and filter by key field or status | GET /expenses (filters) | Expenses |
| 5 | Track status: Planned, Paid | status column + CHECK constraint | All screens |
| 6 | Summary dashboard with record counts by status | GET /summary/status-counts | Dashboard |
| Business rule | Amount positive, monthly totals by category | CHECK(amount>0), GET /summary/monthly-by-category | Dashboard |
| 8 | Calculator for quick sums | — | Calculator |

## PROMPT_LOG.md (required per instruction.pdf)
- Records every AI-assisted tool and subagent prompt from the first prompt onward.
- Columns: Date | Tool and model | Exact prompt | What it returned | Exact error | Fix | Code before and after.
- Records only what happened; nothing invented.

## Acceptance (T2 done when)
- Spec-reviewer subagent verdict: PASS (compare SPEC.md against instruction.pdf and problem statement requirements; list every gap, extra, wrong behaviour).
