# Personal Expense Tracker

Student: Karthik P, USN 1TD25CS139
Skill Lab: AI Assisted Software Development (1BCSK307), 2026-2027

A digital Personal Expense Tracker built with **Python, Streamlit, FastAPI, SQLite, Virtual Environment and Git**. All database operations go through a REST API backend.

## Features

1. **Add a new expense** — Title, Category, Amount, Date, Status (Planned/Paid)
2. **View all records** — Table view of all expenses on the Expenses page
3. **Edit and delete** — Modify any record; delete with confirmation
4. **Search and filter** — On the Expenses page, by title, category, status, date range, and amount range
5. **Track status** — Planned or Paid on every expense
6. **Summary dashboard** — Record counts by status, monthly totals by category with chart (Overview page)
7. **Charts** — Spending by day, share by category, month-by-month trends
8. **Calculator** — Built-in calculator for quick sums
9. **Dark glass design** — Modern liquid-glass UI with dark theme

## Tech Stack

- Python 3.14
- Streamlit (frontend)
- FastAPI (REST API backend)
- SQLite (`expenses.db`)
- Virtual Environment (`.venv`)
- Git

## Project Structure

```
expense-tracker/
├── backend/
│   ├── __init__.py
│   ├── main.py          # FastAPI app + all endpoints
│   ├── crud.py          # Database CRUD operations
│   ├── database.py      # SQLite connection + schema
│   ├── errors.py        # Standard error format
│   └── schemas.py       # Pydantic validation schemas
├── frontend/
│   ├── __init__.py
│   ├── app.py           # Streamlit app + navigation
│   ├── api_client.py    # REST API calls
│   ├── calc.py          # Calculator logic
│   ├── ui.py            # Shared colours, CSS, money formatting
│   ├── static/          # Fonts (Plex) and static assets
│   └── views/
│       ├── __init__.py
│       ├── add_expense.py
│       ├── calculator.py
│       ├── charts.py
│       ├── dashboard.py
│       └── records.py
├── tests/
│   ├── conftest.py
│   ├── test_calculator.py   # Calculator tests
│   ├── test_validation.py   # Database constraint tests
│   ├── test_schemas.py      # Pydantic schema tests
│   └── test_endpoints.py    # API endpoint tests
├── .streamlit/
│   └── config.toml        # Dark theme + static serving
├── docs/
│   ├── screenshots/       # Screenshots of every screen
│   └── report/
├── expenses.db            # SQLite database (excluded from Git)
├── requirements.txt
├── .coveragerc
├── run.bat                # Double-click to start both servers
├── SPEC.md                # Full specification
├── PROGRESS.md            # Project progress tracker
├── PROMPT_LOG.md          # AI-assisted development log
└── .gitignore
```

## Quick Start

### Option 1: Double-click run.bat
Double-click `run.bat` in the project folder. It starts the API (port 8000) and Streamlit UI (port 8501) automatically.

### Option 2: Manual start
```bash
# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the API backend
python -m uvicorn backend.main:app --port 8000

# In another terminal, start the frontend
python -m streamlit run frontend/app.py --server.port 8501
```

Then open http://localhost:8501 in your browser.

## Pages

- **Overview** — Status counts, monthly totals by category, latest expenses
- **Charts** — Spending by day, share by category, month-by-month trends
- **Expenses** — All records table with search, filters, edit and delete
- **Add expense** — Add a new expense form
- **Calculator** — Built-in calculator

Search and filter now live on the **Expenses** page (title, category, status, date range, amount range).

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | /health | Server health check |
| GET | /categories | List all categories |
| POST | /categories | Add a category |
| POST | /expenses | Add an expense |
| GET | /expenses | List/search/filter expenses |
| GET | /expenses/{id} | Get one expense |
| PUT | /expenses/{id} | Edit an expense |
| DELETE | /expenses/{expense_id} | Delete an expense |
| GET | /summary/status-counts | Count by status |
| GET | /summary/monthly-by-category | Monthly totals by category |

Interactive API docs: http://localhost:8000/docs

## Database

`expenses.db` (SQLite) with two tables:

- **categories**: id, name (unique, case-insensitive). Seeded: Food, Travel, Bills, Shopping, Other
- **expenses**: id, title, category_id (FK), amount (> 0), expense_date (YYYY-MM-DD), status (Planned/Paid, default Planned)

`PRAGMA foreign_keys=ON` is enforced on every connection.

## Validation

- Title and category: not blank
- Amount: number above 0, max 2 decimal places
- Date: real calendar date in YYYY-MM-DD format
- Status: Planned or Paid only
- Unknown category rejected
- All errors return: `{"error": {"code", "message", "fields"}}`

## Testing

```bash
.venv\Scripts\python.exe -m pytest tests/ -v
```

50 tests pass.

## Screenshots

See `docs/screenshots/`:
- 01_overview.png — Status counts + monthly totals chart
- 02_charts.png — Spending by day and category share
- 03_expenses.png — Table with search, filters, edit/delete
- 04_add_expense.png — Add expense form
- 05_calculator.png — Built-in calculator

## GitHub

Repository: `personal-expense-tracker` (public)

## Assumptions & Notes

- Backend must be running before the frontend can load data ("API is not running" banner shown otherwise)
- All database access is through the REST API — no direct SQLite access in `frontend/`
- Categories are seeded automatically on first run
