"""FastAPI backend for Personal Expense Tracker.

Modern async backend with rate limiting, CORS, and proper error handling.
"""

import csv
import io
from contextlib import asynccontextmanager
from datetime import date
from decimal import Decimal
from typing import List, Optional

from fastapi import FastAPI, Query, UploadFile, File, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from pathlib import Path
from backend.database import get_connection, init_db, close_connection, get_setting, set_setting
from backend.errors import AppError, validation_error, not_found_error
import sqlite3
from backend.schemas import (
    BudgetCreate, BudgetOut,
    CategoryCreate, CategoryOut,
    ExpenseCreate, ExpenseOut,
    ExpenseUpdate,
)
from backend import crud


# Rate limiter
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="Personal Expense Tracker",
    version="2.0.0",
    description="Personal Expense Tracker API with async support, rate limiting, and CORS",
)

# Add rate limiter state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    await init_db()


@app.on_event("shutdown")
async def shutdown():
    await close_connection()


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content=exc.detail)


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=422,
        content={"error": {"code": "validation_error", "message": str(exc), "fields": []}},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    fields = []
    messages = []
    for e in errors:
        loc = ".".join(str(x) for x in e.get("loc", []))
        fields.append(loc)
        messages.append(e.get("msg", ""))
    message = "; ".join(messages) if messages else "Invalid input"
    return JSONResponse(
        status_code=422,
        content={"error": {"code": "validation_error", "message": message, "fields": fields}},
    )


@app.exception_handler(sqlite3.IntegrityError)
async def integrity_error_handler(request: Request, exc: sqlite3.IntegrityError):
    msg = str(exc)
    if "FOREIGN KEY" in msg.upper():
        return JSONResponse(
            status_code=404,
            content={"error": {"code": "not_found", "message": "Referenced record not found", "fields": []}},
        )
    return JSONResponse(
        status_code=422,
        content={"error": {"code": "validation_error", "message": msg, "fields": []}},
    )


# --- Health ---

@app.get("/health", tags=["health"])
@limiter.limit("60/minute")
async def health(request: Request):
    return {"status": "ok", "version": "2.0.0"}


# --- Categories ---

@app.get("/categories", response_model=List[CategoryOut], tags=["categories"])
@limiter.limit("60/minute")
async def list_categories(request: Request):
    return await crud.list_categories()


@app.post("/categories", response_model=CategoryOut, status_code=201, tags=["categories"])
@limiter.limit("30/minute")
async def create_category(request: Request, category_in: CategoryCreate):
    return await crud.create_category(category_in)


@app.delete("/categories/{category_id}", status_code=204, tags=["categories"])
@limiter.limit("30/minute")
async def delete_category(request: Request, category_id: int):
    ok = await crud.delete_category(category_id)
    if not ok:
        raise not_found_error("Category")
    return None


# --- Expenses ---

@app.post("/expenses", response_model=ExpenseOut, status_code=201, tags=["expenses"])
@limiter.limit("30/minute")
async def create_expense(request: Request, expense_in: ExpenseCreate):
    return await crud.create_expense(expense_in)


@app.get("/expenses", response_model=List[ExpenseOut], tags=["expenses"])
@limiter.limit("60/minute")
async def list_expenses(
    request: Request,
    text: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    amount_min: Optional[float] = Query(None),
    amount_max: Optional[float] = Query(None),
    offset: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
):
    return await crud.list_expenses(
        text=text,
        category=category,
        status=status,
        date_from=date_from,
        date_to=date_to,
        amount_min=amount_min,
        amount_max=amount_max,
        offset=offset,
        limit=limit,
    )


@app.get("/expenses/count", tags=["expenses"])
@limiter.limit("60/minute")
async def count_expenses(
    request: Request,
    text: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    amount_min: Optional[float] = Query(None),
    amount_max: Optional[float] = Query(None),
):
    return {"count": await crud.count_expenses(
        text=text, category=category, status=status,
        date_from=date_from, date_to=date_to,
        amount_min=amount_min, amount_max=amount_max,
    )}


@app.get("/expenses/{expense_id}", response_model=ExpenseOut, tags=["expenses"])
@limiter.limit("60/minute")
async def get_expense(request: Request, expense_id: int):
    expense = await crud.get_expense(expense_id)
    if expense is None:
        raise not_found_error("Expense")
    return expense


@app.put("/expenses/{expense_id}", response_model=ExpenseOut, tags=["expenses"])
@limiter.limit("30/minute")
async def update_expense(request: Request, expense_id: int, expense_in: ExpenseUpdate):
    expense = await crud.update_expense(expense_id, expense_in)
    if expense is None:
        raise not_found_error("Expense")
    return expense


@app.delete("/expenses/{expense_id}", status_code=204, tags=["expenses"])
@limiter.limit("30/minute")
async def delete_expense(request: Request, expense_id: int):
    ok = await crud.delete_expense(expense_id)
    if not ok:
        raise not_found_error("Expense")
    return None


# --- Summary ---

@app.get("/summary/status-counts", tags=["summary"])
@limiter.limit("60/minute")
async def summary_status_counts(request: Request):
    return await crud.summary_status_counts()


@app.get("/summary/monthly-by-category", tags=["summary"])
@limiter.limit("60/minute")
async def summary_monthly_by_category(request: Request):
    return await crud.summary_monthly_by_category()


# --- Budgets ---

@app.get("/budgets", response_model=List[BudgetOut], tags=["budgets"])
@limiter.limit("60/minute")
async def list_budgets(request: Request):
    return await crud.list_budgets()


@app.post("/budgets", response_model=BudgetOut, status_code=201, tags=["budgets"])
@limiter.limit("30/minute")
async def create_budget(request: Request, budget_in: BudgetCreate):
    return await crud.create_budget(budget_in)


@app.put("/budgets/{budget_id}", response_model=BudgetOut, tags=["budgets"])
@limiter.limit("30/minute")
async def update_budget(request: Request, budget_id: int, limit_amount: float):
    return await crud.update_budget(budget_id, limit_amount)


@app.delete("/budgets/{budget_id}", status_code=204, tags=["budgets"])
@limiter.limit("30/minute")
async def delete_budget(request: Request, budget_id: int):
    ok = await crud.delete_budget(budget_id)
    if not ok:
        raise not_found_error("Budget")
    return None


@app.get("/budgets/{month}/spending", tags=["budgets"])
@limiter.limit("60/minute")
async def budget_spending(request: Request, month: str):
    return await crud.get_budget_spending(month)


# --- Receipts ---

@app.post("/expenses/{expense_id}/receipt", tags=["receipts"])
@limiter.limit("10/minute")
async def upload_receipt(request: Request, expense_id: int, file: UploadFile = File(...)):
    contents = await file.read()
    result = await crud.upload_receipt(expense_id, file.filename or "receipt", contents)
    return result


@app.post("/expenses/import", tags=["expenses"])
@limiter.limit("10/minute")
async def import_expenses(request: Request, file: UploadFile = File(...)):
    contents = await file.read()
    # Parse CSV and insert expenses
    import csv
    import io
    from datetime import date
    
    text = contents.decode("utf-8")
    reader = csv.DictReader(io.StringIO(text))
    created = 0
    errors = []
    
    async with get_connection_context() as conn:
        for row_num, row in enumerate(reader, start=2):
            try:
                title = row.get("Title", "").strip()
                category_name = row.get("Category", "").strip()
                amount_str = row.get("Amount", "").strip()
                date_str = row.get("Date", "").strip()
                status = row.get("Status", "Planned").strip()
                
                if not title:
                    errors.append({"row": row_num, "title": "", "errors": ["Title is required"]})
                    continue
                if not category_name:
                    errors.append({"row": row_num, "title": title, "errors": ["Category is required"]})
                    continue
                try:
                    amount = float(amount_str)
                    if amount <= 0:
                        raise ValueError()
                except ValueError:
                    errors.append({"row": row_num, "title": title, "errors": ["Amount must be a number greater than 0"]})
                    continue
                try:
                    expense_date = date.fromisoformat(date_str)
                except ValueError:
                    errors.append({"row": row_num, "title": title, "errors": ["Invalid date format (use YYYY-MM-DD)"]})
                    continue
                if status not in ("Planned", "Paid"):
                    errors.append({"row": row_num, "title": title, "errors": ["Status must be Planned or Paid"]})
                    continue
                
                # Find category
                cur = await conn.execute("SELECT id FROM categories WHERE name = ?", (category_name,))
                cat_row = await cur.fetchone()
                if cat_row is None:
                    errors.append({"row": row_num, "title": title, "errors": [f"Category '{category_name}' not found"]})
                    continue
                
                await conn.execute(
                    "INSERT INTO expenses (title, category_id, amount, expense_date, status) VALUES (?, ?, ?, ?, ?)",
                    (title, cat_row["id"], amount, expense_date.isoformat(), status),
                )
                created += 1
            except Exception as e:
                errors.append({"row": row_num, "title": row.get("Title", ""), "errors": [str(e)]})
    
        await conn.commit()
    
    return {"created": created, "errors": errors, "error_rows": errors}


@app.get("/expenses/{expense_id}/receipts", tags=["receipts"])
@limiter.limit("60/minute")
async def list_receipts(request: Request, expense_id: int):
    return await crud.list_receipts(expense_id)


@app.delete("/receipts/{receipt_id}", status_code=204, tags=["receipts"])
@limiter.limit("30/minute")
async def delete_receipt(request: Request, receipt_id: int):
    ok = await crud.delete_receipt(receipt_id)
    if not ok:
        raise not_found_error("Receipt")
    return None


@app.get("/receipts/{receipt_id}/file", tags=["receipts"])
@limiter.limit("30/minute")
async def get_receipt_file(request: Request, receipt_id: int):
    async with get_connection_context() as conn:
        cur = await conn.execute("SELECT file_path, filename FROM receipts WHERE id = ?", (receipt_id,))
        row = await cur.fetchone()
        if row is None:
            raise not_found_error("Receipt")
        return FileResponse(row["file_path"], filename=row["filename"])


@app.get("/expenses/{expense_id}/receipts/{receipt_id}/file", tags=["receipts"])
@limiter.limit("30/minute")
async def get_receipt_file_by_expense(request: Request, expense_id: int, receipt_id: int):
    async with get_connection_context() as conn:
        cur = await conn.execute("SELECT file_path, filename FROM receipts WHERE id = ? AND expense_id = ?", (receipt_id, expense_id))
        row = await cur.fetchone()
        if row is None:
            raise not_found_error("Receipt")
        return FileResponse(row["file_path"], filename=row["filename"])


# --- Settings ---

@app.get("/settings", tags=["settings"])
@limiter.limit("60/minute")
async def get_settings(request: Request):
    return await crud.get_all_settings()


@app.get("/settings/{key}", tags=["settings"])
@limiter.limit("60/minute")
async def get_setting(request: Request, key: str):
    value = await crud.get_setting(key)
    if value is None:
        raise not_found_error("Setting")
    return {"key": key, "value": value}


@app.post("/settings/{key}", tags=["settings"])
@limiter.limit("30/minute")
async def set_setting(request: Request, key: str, value: str):
    await crud.set_setting(key, value)
    return {"key": key, "value": value}


@app.delete("/settings/{key}", tags=["settings"])
@limiter.limit("30/minute")
async def delete_setting(request: Request, key: str):
    ok = await crud.delete_setting(key)
    if not ok:
        raise not_found_error("Setting")
    return {"key": key, "deleted": True}


# --- Recurring expenses ---

@app.post("/expenses/{expense_id}/recurring", tags=["recurring"])
@limiter.limit("30/minute")
async def mark_recurring(request: Request, expense_id: int, recurrence_type: str = "monthly"):
    if recurrence_type not in ("monthly",):
        raise validation_error("Invalid recurrence type", fields=["recurrence_type"])
    async with get_connection_context() as conn:
        cur = await conn.execute("SELECT id FROM expenses WHERE id = ?", (expense_id,))
        existing = await cur.fetchone()
        if existing is None:
            raise not_found_error("Expense")
        await conn.execute(
            "UPDATE expenses SET recurring = 1, recurrence_type = ? WHERE id = ?",
            (recurrence_type, expense_id),
        )
        await conn.commit()
        return {"id": expense_id, "recurring": True, "recurrence_type": recurrence_type}


@app.post("/expenses/recurring/generate", tags=["recurring"])
@limiter.limit("10/minute")
async def generate_recurring(request: Request):
    created = await crud.generate_recurring_expenses()
    return {"created": created, "count": len(created)}

