"""CRUD operations for categories and expenses."""

from typing import List, Optional
from datetime import date

from backend.database import get_connection
from backend.errors import validation_error, not_found_error
from backend.schemas import BudgetCreate, BudgetOut, CategoryCreate, CategoryOut, ExpenseCreate, ExpenseOut, ExpenseUpdate


# --- Categories ---

def list_categories() -> List[CategoryOut]:
    conn = get_connection()
    try:
        rows = conn.execute("SELECT id, name FROM categories ORDER BY name").fetchall()
        return [CategoryOut(id=r["id"], name=r["name"]) for r in rows]
    finally:
        conn.close()


def create_category(category_in: CategoryCreate) -> CategoryOut:
    import sqlite3
    conn = get_connection()
    try:
        try:
            cur = conn.execute(
                "INSERT INTO categories (name) VALUES (?)", (category_in.name,)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.rollback()
            raise validation_error("Category already exists", fields=["name"])
        cat_id = cur.lastrowid
        row = conn.execute("SELECT id, name FROM categories WHERE id = ?", (cat_id,)).fetchone()
        return CategoryOut(id=row["id"], name=row["name"])
    finally:
        conn.close()


# --- Expenses ---

def create_expense(expense_in: ExpenseCreate) -> ExpenseOut:
    conn = get_connection()
    try:
        cat = conn.execute("SELECT id FROM categories WHERE id = ?", (expense_in.category_id,)).fetchone()
        if cat is None:
            raise not_found_error("Category")
        cur = conn.execute(
            """
            INSERT INTO expenses (title, category_id, amount, expense_date, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                expense_in.title,
                expense_in.category_id,
                float(expense_in.amount),
                expense_in.expense_date.isoformat(),
                expense_in.status,
            ),
        )
        conn.commit()
        exp_id = cur.lastrowid
        row = conn.execute(
            "SELECT id, title, category_id, amount, expense_date, status FROM expenses WHERE id = ?",
            (exp_id,),
        ).fetchone()
        return ExpenseOut(
            id=row["id"],
            title=row["title"],
            category_id=row["category_id"],
            amount=row["amount"],
            expense_date=row["expense_date"],
            status=row["status"],
        )
    finally:
        conn.close()


def list_expenses(
    text: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    amount_min: Optional[float] = None,
    amount_max: Optional[float] = None,
) -> List[ExpenseOut]:
    conn = get_connection()
    try:
        query = "SELECT id, title, category_id, amount, expense_date, status FROM expenses WHERE 1=1"
        params: list = []
        if text:
            query += " AND title LIKE ?"
            params.append(f"%{text}%")
        if category:
            query += """ AND category_id IN (SELECT id FROM categories WHERE name = ?)"""
            params.append(category)
        if status:
            query += " AND status = ?"
            params.append(status)
        if date_from:
            query += " AND expense_date >= ?"
            params.append(date_from.isoformat())
        if date_to:
            query += " AND expense_date <= ?"
            params.append(date_to.isoformat())
        if amount_min is not None:
            query += " AND amount >= ?"
            params.append(amount_min)
        if amount_max is not None:
            query += " AND amount <= ?"
            params.append(amount_max)
        query += " ORDER BY expense_date DESC, id DESC"
        rows = conn.execute(query, params).fetchall()
        return [
            ExpenseOut(
                id=r["id"],
                title=r["title"],
                category_id=r["category_id"],
                amount=r["amount"],
                expense_date=r["expense_date"],
                status=r["status"],
            )
            for r in rows
        ]
    finally:
        conn.close()


def get_expense(expense_id: int) -> Optional[ExpenseOut]:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, title, category_id, amount, expense_date, status FROM expenses WHERE id = ?",
            (expense_id,),
        ).fetchone()
        if row is None:
            return None
        return ExpenseOut(
            id=row["id"],
            title=row["title"],
            category_id=row["category_id"],
            amount=row["amount"],
            expense_date=row["expense_date"],
            status=row["status"],
        )
    finally:
        conn.close()


def update_expense(expense_id: int, expense_in: ExpenseUpdate) -> Optional[ExpenseOut]:
    conn = get_connection()
    try:
        existing = conn.execute("SELECT id FROM expenses WHERE id = ?", (expense_id,)).fetchone()
        if existing is None:
            return None
        update_data = expense_in.model_dump(exclude_unset=True)
        if not update_data:
            return get_expense(expense_id)
        if "amount" in update_data:
            update_data["amount"] = float(update_data["amount"])
        if "expense_date" in update_data:
            update_data["expense_date"] = update_data["expense_date"].isoformat()
        set_clause = ", ".join(f"{k} = ?" for k in update_data)
        values = list(update_data.values()) + [expense_id]
        conn.execute(f"UPDATE expenses SET {set_clause} WHERE id = ?", values)
        conn.commit()
        return get_expense(expense_id)
    finally:
        conn.close()


def delete_expense(expense_id: int) -> bool:
    conn = get_connection()
    try:
        cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def summary_status_counts() -> dict:
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT status, COUNT(*) AS c FROM expenses GROUP BY status"
        ).fetchall()
        return {r["status"]: r["c"] for r in rows}
    finally:
        conn.close()


def summary_monthly_by_category() -> dict:
    """Monthly totals, Paid and Planned separate.

    Returns: {"2026-12": {"Food": {"Paid": 12.5, "Planned": 3.0}, ...}}
    """
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT substr(expense_date, 1, 7) AS month,
                   c.name AS category,
                   e.status,
                   SUM(e.amount) AS total
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            GROUP BY month, c.name, e.status
            ORDER BY month, c.name, e.status
            """
        ).fetchall()
        result: dict = {}
        for r in rows:
            month = r["month"]
            category = r["category"]
            status = r["status"]
            total = r["total"]
            result.setdefault(month, {}).setdefault(category, {})[status] = total
        return result
    finally:
        conn.close()


# --- Budgets ---


def list_budgets() -> List[BudgetOut]:
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT id, category_id, month, limit_amount FROM budgets ORDER BY month, category_id"
        ).fetchall()
        return [BudgetOut(id=r["id"], category_id=r["category_id"], month=r["month"], limit_amount=r["limit_amount"]) for r in rows]
    finally:
        conn.close()


def create_budget(budget_in: BudgetCreate) -> BudgetOut:
    conn = get_connection()
    try:
        # Verify category exists
        cat = conn.execute("SELECT id FROM categories WHERE id = ?", (budget_in.category_id,)).fetchone()
        if cat is None:
            raise not_found_error("Category")
        try:
            cur = conn.execute(
                "INSERT INTO budgets (category_id, month, limit_amount) VALUES (?, ?, ?)",
                (budget_in.category_id, budget_in.month, float(budget_in.limit_amount)),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise validation_error("Budget already exists for this category and month", fields=["category_id", "month"])
        bud_id = cur.lastrowid
        row = conn.execute("SELECT id, category_id, month, limit_amount FROM budgets WHERE id = ?", (bud_id,)).fetchone()
        return BudgetOut(id=row["id"], category_id=row["category_id"], month=row["month"], limit_amount=row["limit_amount"])
    finally:
        conn.close()


def update_budget(budget_id: int, limit_amount: float) -> BudgetOut:
    conn = get_connection()
    try:
        existing = conn.execute("SELECT id FROM budgets WHERE id = ?", (budget_id,)).fetchone()
        if existing is None:
            raise not_found_error("Budget")
        conn.execute("UPDATE budgets SET limit_amount = ? WHERE id = ?", (float(limit_amount), budget_id))
        conn.commit()
        row = conn.execute("SELECT id, category_id, month, limit_amount FROM budgets WHERE id = ?", (budget_id,)).fetchone()
        return BudgetOut(id=row["id"], category_id=row["category_id"], month=row["month"], limit_amount=row["limit_amount"])
    finally:
        conn.close()


def delete_budget(budget_id: int) -> bool:
    conn = get_connection()
    try:
        cur = conn.execute("DELETE FROM budgets WHERE id = ?", (budget_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def get_budget_spending(month: str) -> dict:
    """Return {category_id: spent_amount} for a given month (YYYY-MM)."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT category_id, SUM(amount) AS total
            FROM expenses
            WHERE substr(expense_date, 1, 7) = ?
            GROUP BY category_id
            """,
            (month,),
        ).fetchall()
        return {r["category_id"]: r["total"] for r in rows}
    finally:
        conn.close()
