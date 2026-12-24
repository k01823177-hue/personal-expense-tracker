# SPEC — Personal Expense Tracker
Student: Karthik P, USN 1TD25CS139. Skill Lab: AI Assisted Software Development (1BCSK307), 2026-2027.

Source: HERMES_PLAN.md section 6. Requirement documents: instruction.pdf, problem statement (USN 1TD25CS139, database expenses.db).

## Folder layout
```
backend/     main.py, database.py, schemas.py, crud.py, errors.py, routes/
frontend/    app.py, api_client.py, pages/
tests/       conftest.py, test_expenses.py, test_validation.py, test_summary.py
docs/        screenshots/ report/
README.md, PROMPT_LOG.md, PROGRESS.md, SPEC.md, requirements.txt, .gitignore
```
Keep the three teacher input files (instruction.pdf, New_List_Problem_Statements (1).xlsx, AI Skill Lab Report format.docx) out of GitHub (.gitignore).

## Database — expenses.db
- `PRAGMA foreign_keys=ON` on every connection.
- **categories**: id INTEGER PRIMARY KEY; name TEXT NOT NULL UNIQUE (case-insensitive). Seed: Food, Travel, Bills, Shopping, Other.
- **expenses**: id INTEGER PRIMARY KEY; title TEXT NOT NULL (not blank); category_id INTEGER NOT NULL REFERENCES categories(id); amount REAL NOT NULL CHECK(amount > 0); expense_date TEXT NOT NULL (YYYY-MM-DD); status TEXT NOT NULL DEFAULT 'Planned' CHECK(status IN ('Planned', 'Paid')).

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
- Screens: Dashboard, Add Expense, All Expenses, Search and Filter.
- Dashboard: status counts, monthly totals table and chart.
- All Expenses: table view with edit and delete (delete with confirmation).
- Clear messages for errors and for "API is not running".

## Acceptance (T2 done when)
- Spec-reviewer subagent verdict: PASS (compare SPEC.md against instruction.pdf and problem statement requirements; list every gap, extra, wrong behaviour).
