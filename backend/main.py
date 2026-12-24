"""FastAPI backend for Personal Expense Tracker."""

from contextlib import asynccontextmanager
from datetime import date
from decimal import Decimal
from typing import List, Optional

from fastapi import FastAPI, Query, UploadFile, File
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, FileResponse

from pathlib import Path
from backend.database import init_db
from backend.errors import AppError, validation_error, not_found_error
import sqlite3
from backend.schemas import (
    BudgetCreate, BudgetOut,
    CategoryCreate, CategoryOut,
    ExpenseCreate, ExpenseOut,
    ExpenseUpdate,
)
from backend import crud

# Ensure tables exist on import (TestClient does not run lifespan)
init_db()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Personal Expense Tracker", version="1.0.0", lifespan=lifespan)


@app.exception_handler(AppError)
async def app_error_handler(request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content=exc.detail)


@app.exception_handler(ValueError)
async def value_error_handler(request, exc: ValueError):
    return JSONResponse(
        status_code=422,
        content={"error": {"code": "validation_error", "message": str(exc), "fields": []}},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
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
async def integrity_error_handler(request, exc: sqlite3.IntegrityError):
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
def health():
    return {"status": "ok"}


# --- Categories ---

@app.get("/categories", response_model=List[CategoryOut], tags=["categories"])
def list_categories():
    return crud.list_categories()


@app.post("/categories", response_model=CategoryOut, status_code=201, tags=["categories"])
def create_category(category_in: CategoryCreate):
    return crud.create_category(category_in)


# --- Expenses ---

@app.post("/expenses", response_model=ExpenseOut, status_code=201, tags=["expenses"])
def create_expense(expense_in: ExpenseCreate):
    return crud.create_expense(expense_in)


@app.get("/expenses", response_model=List[ExpenseOut], tags=["expenses"])
def list_expenses(
    text: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    amount_min: Optional[Decimal] = Query(None),
    amount_max: Optional[Decimal] = Query(None),
):
    return crud.list_expenses(
        text=text,
        category=category,
        status=status,
        date_from=date_from,
        date_to=date_to,
        amount_min=float(amount_min) if amount_min is not None else None,
        amount_max=float(amount_max) if amount_max is not None else None,
    )


@app.get("/expenses/{expense_id}", response_model=ExpenseOut, tags=["expenses"])
def get_expense(expense_id: int):
    expense = crud.get_expense(expense_id)
    if expense is None:
        raise not_found_error("Expense")
    return expense


@app.put("/expenses/{expense_id}", response_model=ExpenseOut, tags=["expenses"])
def update_expense_endpoint(expense_id: int, expense_in: ExpenseUpdate):
    expense = crud.update_expense(expense_id, expense_in)
    if expense is None:
        raise not_found_error("Expense")
    return expense


@app.delete("/expenses/{expense_id}", status_code=204, tags=["expenses"])
def delete_expense_endpoint(expense_id: int):
    deleted = crud.delete_expense(expense_id)
    if not deleted:
        raise not_found_error("Expense")
    return None


@app.get("/summary/status-counts", tags=["summary"])
def summary_status_counts_endpoint():
    return crud.summary_status_counts()


@app.get("/summary/monthly-by-category", tags=["summary"])
def summary_monthly_by_category_endpoint():
    return crud.summary_monthly_by_category()


# --- Budgets ---


@app.get("/budgets", response_model=List[BudgetOut], tags=["budgets"])
def list_budgets():
    return crud.list_budgets()


@app.post("/budgets", response_model=BudgetOut, status_code=201, tags=["budgets"])
def create_budget(budget_in: BudgetCreate):
    return crud.create_budget(budget_in)


@app.put("/budgets/{budget_id}", response_model=BudgetOut, tags=["budgets"])
def update_budget(budget_id: int, limit_amount: float):
    return crud.update_budget(budget_id, limit_amount)


@app.delete("/budgets/{budget_id}", status_code=204, tags=["budgets"])
def delete_budget(budget_id: int):
    ok = crud.delete_budget(budget_id)
    if not ok:
        raise not_found_error("Budget")
    return None


@app.get("/budgets/{month}/spending", tags=["budgets"])
def budget_spending(month: str):
    return crud.get_budget_spending(month)


# --- Receipts ---


@app.post("/expenses/{expense_id}/receipt", tags=["receipts"])
def upload_receipt(expense_id: int, file: UploadFile = File(...)):
    contents = file.file.read()
    result = crud.upload_receipt(expense_id, file.filename or "receipt", contents)
    return result


@app.get("/expenses/{expense_id}/receipts", tags=["receipts"])
def list_receipts(expense_id: int):
    return crud.list_receipts(expense_id)


@app.delete("/receipts/{receipt_id}", status_code=204, tags=["receipts"])
def delete_receipt(receipt_id: int):
    ok = crud.delete_receipt(receipt_id)
    if not ok:
        raise not_found_error("Receipt")
    return None


@app.get("/receipts/{receipt_id}/file", tags=["receipts"])
def get_receipt_file(receipt_id: int):
    conn = get_connection()
    try:
        row = conn.execute("SELECT file_path, filename FROM receipts WHERE id = ?", (receipt_id,)).fetchone()
        if row is None:
            raise not_found_error("Receipt")
        return FileResponse(row["file_path"], filename=row["filename"])
    finally:
        conn.close()


@app.get("/expenses/{expense_id}/receipts/{receipt_id}/file", tags=["receipts"])
def get_receipt_file_by_expense(expense_id: int, receipt_id: int):
    conn = get_connection()
    try:
        row = conn.execute("SELECT file_path, filename FROM receipts WHERE id = ? AND expense_id = ?", (receipt_id, expense_id)).fetchone()
        if row is None:
            raise not_found_error("Receipt")
        return FileResponse(row["file_path"], filename=row["filename"])
    finally:
        conn.close()


# --- Recurring expenses ---


@app.post("/expenses/{expense_id}/recurring", tags=["recurring"])
def mark_recurring(expense_id: int, recurrence_type: str = "monthly"):
    if recurrence_type not in ("monthly",):
        raise validation_error("Invalid recurrence type", fields=["recurrence_type"])
    conn = get_connection()
    try:
        existing = conn.execute("SELECT id FROM expenses WHERE id = ?", (expense_id,)).fetchone()
        if existing is None:
            raise not_found_error("Expense")
        conn.execute(
            "UPDATE expenses SET recurring = 1, recurrence_type = ? WHERE id = ?",
            (recurrence_type, expense_id),
        )
        conn.commit()
        return {"id": expense_id, "recurring": True, "recurrence_type": recurrence_type}
    finally:
        conn.close()


@app.post("/expenses/recurring/generate", tags=["recurring"])
def generate_recurring():
    created = crud.generate_recurring_expenses()
    return {"created": created, "count": len(created)}


# --- Settings ---


@app.get("/settings", tags=["settings"])
def get_settings():
    return crud.get_all_settings()


@app.get("/settings/{key}", tags=["settings"])
def get_setting(key: str):
    value = crud.get_setting(key)
    if value is None:
        raise not_found_error("Setting")
    return {"key": key, "value": value}


@app.post("/settings/{key}", tags=["settings"])
def set_setting(key: str, value: str):
    crud.set_setting(key, value)
    return {"key": key, "value": value}


@app.delete("/settings/{key}", tags=["settings"])
def delete_setting(key: str):
    value = crud.get_setting(key)
    if value is None:
        raise not_found_error("Setting")
    conn = get_connection()
    try:
        conn.execute("DELETE FROM user_settings WHERE key = ?", (key,))
        conn.commit()
    finally:
        conn.close()
    return {"key": key, "deleted": True}
