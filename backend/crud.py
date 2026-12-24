"""CRUD operations for categories and expenses.

Async-first CRUD with pagination, batch operations, and proper error handling.
"""

from typing import List, Optional, Dict, Any, Tuple
from datetime import date, datetime
import sqlite3

from backend.database import get_connection, get_connection_context, RECEIPTS_DIR
from backend.errors import validation_error, not_found_error
from backend.schemas import (
    BudgetCreate, BudgetOut,
    CategoryCreate, CategoryOut,
    ExpenseCreate, ExpenseOut, ExpenseUpdate,
)


# =============================================================================
# Categories
# =============================================================================

async def list_categories() -> List[CategoryOut]:
    """List all categories ordered by name."""
    async with get_connection_context() as conn:
        cur = await conn.execute("SELECT id, name FROM categories ORDER BY name")
        rows = await cur.fetchall()
        return [CategoryOut(id=row["id"], name=row["name"]) for row in rows]


async def create_category(category_in: CategoryCreate) -> CategoryOut:
    """Create a new category."""
    async with get_connection_context() as conn:
        try:
            cur = await conn.execute(
                "INSERT INTO categories (name) VALUES (?)",
                (category_in.name.strip(),),
            )
            await conn.commit()
        except sqlite3.IntegrityError:
            await conn.rollback()
            raise validation_error("Category already exists", fields=["name"])
        cat_id = cur.lastrowid
        cur = await conn.execute("SELECT id, name FROM categories WHERE id = ?", (cat_id,))
        row = await cur.fetchone()
        return CategoryOut(id=row["id"], name=row["name"])


async def delete_category(category_id: int) -> bool:
    """Delete a category if no expenses reference it."""
    async with get_connection_context() as conn:
        cur = await conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        await conn.commit()
        return cur.rowcount > 0


# =============================================================================
# Expenses
# =============================================================================

async def create_expense(expense_in: ExpenseCreate) -> ExpenseOut:
    """Create a new expense."""
    async with get_connection_context() as conn:
        cur = await conn.execute(
            "SELECT id FROM categories WHERE id = ?", (expense_in.category_id,)
        )
        cat = await cur.fetchone()
        if cat is None:
            raise not_found_error("Category")
        cur = await conn.execute(
            """
            INSERT INTO expenses (title, category_id, amount, expense_date, status, recurring, recurrence_type)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                expense_in.title.strip(),
                expense_in.category_id,
                float(expense_in.amount),
                expense_in.expense_date.isoformat(),
                expense_in.status,
                1 if expense_in.recurring else 0,
                expense_in.recurrence_type,
            ),
        )
        await conn.commit()
        exp_id = cur.lastrowid
        cur = await conn.execute(
            "SELECT id, title, category_id, amount, expense_date, status, recurring, recurrence_type FROM expenses WHERE id = ?",
            (exp_id,),
        )
        row = await cur.fetchone()
        return ExpenseOut(
            id=row["id"],
            title=row["title"],
            category_id=row["category_id"],
            amount=row["amount"],
            expense_date=row["expense_date"],
            status=row["status"],
            recurring=bool(row["recurring"]),
            recurrence_type=row["recurrence_type"],
        )


async def list_expenses(
    text: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    amount_min: Optional[float] = None,
    amount_max: Optional[float] = None,
    offset: int = 0,
    limit: int = 100,
) -> List[ExpenseOut]:
    """List expenses with filtering and pagination."""
    async with get_connection_context() as conn:
        query = "SELECT id, title, category_id, amount, expense_date, status, recurring, recurrence_type FROM expenses WHERE 1=1"
        params: List[Any] = []
        if text:
            query += " AND title LIKE ?"
            params.append(f"%{text}%")
        if category:
            query += " AND category_id = (SELECT id FROM categories WHERE name = ?)"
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
        query += " ORDER BY expense_date DESC, id DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        cur = await conn.execute(query, params)
        rows = await cur.fetchall()
        return [
            ExpenseOut(
                id=r["id"],
                title=r["title"],
                category_id=r["category_id"],
                amount=r["amount"],
                expense_date=r["expense_date"],
                status=r["status"],
                recurring=bool(r["recurring"]),
                recurrence_type=r["recurrence_type"],
            )
            for r in rows
        ]


async def count_expenses(
    text: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    amount_min: Optional[float] = None,
    amount_max: Optional[float] = None,
) -> int:
    """Count expenses matching filters."""
    async with get_connection_context() as conn:
        query = "SELECT COUNT(*) FROM expenses WHERE 1=1"
        params: List[Any] = []
        if text:
            query += " AND title LIKE ?"
            params.append(f"%{text}%")
        if category:
            query += " AND category_id = (SELECT id FROM categories WHERE name = ?)"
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
        cur = await conn.execute(query, params)
        row = await cur.fetchone()
        return row[0]


async def get_expense(expense_id: int) -> Optional[ExpenseOut]:
    """Get a single expense by ID."""
    async with get_connection_context() as conn:
        cur = await conn.execute(
            "SELECT id, title, category_id, amount, expense_date, status, recurring, recurrence_type FROM expenses WHERE id = ?",
            (expense_id,),
        )
        row = await cur.fetchone()
        if row is None:
            return None
        return ExpenseOut(
            id=row["id"],
            title=row["title"],
            category_id=row["category_id"],
            amount=row["amount"],
            expense_date=row["expense_date"],
            status=row["status"],
            recurring=bool(row["recurring"]),
            recurrence_type=row["recurrence_type"],
        )


async def update_expense(expense_id: int, expense_in: ExpenseUpdate) -> Optional[ExpenseOut]:
    """Update an expense partially."""
    async with get_connection_context() as conn:
        cur = await conn.execute("SELECT id FROM expenses WHERE id = ?", (expense_id,))
        existing = await cur.fetchone()
        if existing is None:
            return None
        update_data = expense_in.model_dump(exclude_unset=True)
        if not update_data:
            return await get_expense(expense_id)
        if "amount" in update_data:
            update_data["amount"] = float(update_data["amount"])
        if "expense_date" in update_data:
            update_data["expense_date"] = update_data["expense_date"].isoformat()
        set_clause = ", ".join(f"{k} = ?" for k in update_data)
        values = list(update_data.values()) + [expense_id]
        await conn.execute(f"UPDATE expenses SET {set_clause} WHERE id = ?", values)
        await conn.commit()
        return await get_expense(expense_id)


async def delete_expense(expense_id: int) -> bool:
    """Delete an expense."""
    async with get_connection_context() as conn:
        cur = await conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        await conn.commit()
        return cur.rowcount > 0


# =============================================================================
# Summary / Reports
# =============================================================================

async def summary_status_counts() -> dict:
    """Count expenses by status."""
    async with get_connection_context() as conn:
        cur = await conn.execute(
            "SELECT status, COUNT(*) AS c FROM expenses GROUP BY status"
        )
        rows = await cur.fetchall()
        return {r["status"]: r["c"] for r in rows}


async def summary_monthly_by_category() -> dict:
    """Monthly totals by category and status."""
    async with get_connection_context() as conn:
        rows = await conn.execute(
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
        )
        cur = await conn.execute(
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
        )
        rows = await cur.fetchall()
        result: dict = {}
        for r in rows:
            month = r["month"]
            category = r["category"]
            status = r["status"]
            total = r["total"]
            result.setdefault(month, {}).setdefault(category, {})[status] = total
        return result


# =============================================================================
# Budgets
# =============================================================================

async def list_budgets() -> List[BudgetOut]:
    """List all budgets."""
    async with get_connection_context() as conn:
        cur = await conn.execute(
            "SELECT id, category_id, month, limit_amount FROM budgets ORDER BY month, category_id"
        )
        rows = await cur.fetchall()
        return [
            BudgetOut(
                id=r["id"],
                category_id=r["category_id"],
                month=r["month"],
                limit_amount=r["limit_amount"],
            )
            for r in rows
        ]


async def create_budget(budget_in: BudgetCreate) -> BudgetOut:
    """Create a new budget."""
    async with get_connection_context() as conn:
        cat = await conn.execute("SELECT id FROM categories WHERE id = ?", (budget_in.category_id,))
        cat = await cur.fetchone()
        if cat is None:
            raise not_found_error("Category")
        try:
            cur = await conn.execute(
                "INSERT INTO budgets (category_id, month, limit_amount) VALUES (?, ?, ?)",
                (budget_in.category_id, budget_in.month, float(budget_in.limit_amount)),
            )
            await conn.commit()
        except Exception:
            await conn.rollback()
            raise validation_error("Budget already exists for this category and month", fields=["category_id", "month"])
        bud_id = cur.lastrowid
        cur = await conn.execute("SELECT id, category_id, month, limit_amount FROM budgets WHERE id = ?", (bud_id,))
        row = await cur.fetchone()
        return BudgetOut(
            id=row["id"],
            category_id=row["category_id"],
            month=row["month"],
            limit_amount=row["limit_amount"],
        )


async def update_budget(budget_id: int, limit_amount: float) -> BudgetOut:
    """Update a budget's limit amount."""
    async with get_connection_context() as conn:
        existing = await conn.execute("SELECT id FROM budgets WHERE id = ?", (budget_id,))
        existing = await cur.fetchone()
        if existing is None:
            raise not_found_error("Budget")
        await conn.execute("UPDATE budgets SET limit_amount = ? WHERE id = ?", (float(limit_amount), budget_id))
        await conn.commit()
        cur = await conn.execute("SELECT id, category_id, month, limit_amount FROM budgets WHERE id = ?", (budget_id,))
        row = await cur.fetchone()
        return BudgetOut(
            id=row["id"],
            category_id=row["category_id"],
            month=row["month"],
            limit_amount=row["limit_amount"],
        )


async def delete_budget(budget_id: int) -> bool:
    """Delete a budget."""
    async with get_connection_context() as conn:
        cur = await conn.execute("DELETE FROM budgets WHERE id = ?", (budget_id,))
        await conn.commit()
        return cur.rowcount > 0


async def get_budget_spending(month: str) -> dict:
    """Get spending per category for a given month (YYYY-MM)."""
    async with get_connection_context() as conn:
        rows = await conn.execute(
            """
            SELECT category_id, SUM(amount) AS total
            FROM expenses
            WHERE substr(expense_date, 1, 7) = ?
            GROUP BY category_id
            """,
            (month,),
        )
        rows = await cur.fetchall()
        return {r["category_id"]: r["total"] for r in rows}


# =============================================================================
# Receipts
# =============================================================================


async def upload_receipt(expense_id: int, filename: str, file_bytes: bytes) -> dict:
    """Upload a receipt file for an expense."""
    async with get_connection_context() as conn:
        exp = await conn.execute("SELECT id FROM expenses WHERE id = ?", (expense_id,))
        exp = await cur.fetchone()
        if exp is None:
            raise not_found_error("Expense")
        safe_name = filename.replace("/", "_").replace(chr(92), "_")
        file_path = RECEIPTS_DIR / f"expense_{expense_id}_{safe_name}"
        file_path.write_bytes(file_bytes)
        cur = await conn.execute(
            "INSERT INTO receipts (expense_id, filename, file_path, uploaded_at) VALUES (?, ?, ?, ?)",
            (expense_id, filename, str(file_path), date.today().isoformat()),
        )
        await conn.commit()
        rec_id = cur.lastrowid
        cur = await conn.execute("SELECT id, expense_id, filename, file_path, uploaded_at FROM receipts WHERE id = ?", (rec_id,))
        row = await cur.fetchone()
        return {"id": row["id"], "expense_id": row["expense_id"], "filename": row["filename"], "file_path": row["file_path"], "uploaded_at": row["uploaded_at"]}


async def list_receipts(expense_id: int) -> list:
    """List receipts for an expense."""
    async with get_connection_context() as conn:
        cur = await conn.execute("SELECT id, expense_id, filename, file_path, uploaded_at FROM receipts WHERE expense_id = ? ORDER BY uploaded_at DESC", (expense_id,))
        rows = await cur.fetchall()
        return [{"id": r["id"], "expense_id": r["expense_id"], "filename": r["filename"], "file_path": r["file_path"], "uploaded_at": r["uploaded_at"]} for r in rows]


async def delete_receipt(receipt_id: int) -> bool:
    """Delete a receipt."""
    async with get_connection_context() as conn:
        cur = await conn.execute("SELECT file_path FROM receipts WHERE id = ?", (receipt_id,))
        row = await cur.fetchone()
        if row is None:
            raise not_found_error("Receipt")
        try:
            Path(row["file_path"]).unlink()
        except FileNotFoundError:
            pass
        cur = await conn.execute("DELETE FROM receipts WHERE id = ?", (receipt_id,))
        await conn.commit()
        return cur.rowcount > 0


# =============================================================================
# Settings
# =============================================================================

async def get_all_settings() -> dict:
    """Get all settings as a dictionary."""
    async with get_connection_context() as conn:
        cur = await conn.execute("SELECT key, value FROM user_settings")
        rows = await cur.fetchall()
        return {r["key"]: r["value"] for r in rows}


async def get_setting(key: str) -> str | None:
    """Get a single setting value by key."""
    async with get_connection_context() as conn:
        cur = await conn.execute("SELECT value FROM user_settings WHERE key = ?", (key,))
        row = await cur.fetchone()
        return row["value"] if row else None


async def set_setting(key: str, value: str) -> None:
    """Set or update a setting value."""
    async with get_connection_context() as conn:
        await conn.execute(
            "INSERT INTO user_settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        await conn.commit()


async def delete_setting(key: str) -> bool:
    """Delete a setting by key."""
    async with get_connection_context() as conn:
        cur = await conn.execute("SELECT key FROM user_settings WHERE key = ?", (key,))
        existing = await cur.fetchone()
        if existing is None:
            return False
        await conn.execute("DELETE FROM user_settings WHERE key = ?", (key,))
        await conn.commit()
        return True


# =============================================================================
# Recurring expenses
# =============================================================================

async def generate_recurring_expenses() -> list:
    """Generate next month's instances for recurring expenses."""
    from datetime import date, timedelta

    async with get_connection_context() as conn:
        cur = await conn.execute(
            "SELECT id, title, category_id, amount, expense_date, status, recurrence_type "
            "FROM expenses WHERE recurring = 1 AND recurrence_type = 'monthly'"
        )
        rows = await cur.fetchall()

        created = []
        today = date.today()
        if today.month == 12:
            next_month = date(today.year + 1, 1, 1)
        else:
            next_month = date(today.year, today.month + 1, 1)

        for row in rows:
            orig_date = date.fromisoformat(row["expense_date"])
            try:
                next_date = date(next_month.year, next_month.month, orig_date.day)
            except ValueError:
                if next_month.month == 12:
                    following = date(next_month.year + 1, 1, 1)
                else:
                    following = date(next_month.year, next_month.month + 1, 1)
                next_date = following - timedelta(days=1)

            cur = await conn.execute(
                "SELECT id FROM expenses WHERE title = ? AND category_id = ? AND amount = ? AND expense_date = ? AND recurring = 1",
                (row["title"], row["category_id"], row["amount"], next_date.isoformat()),
            )
            existing = await cur.fetchone()
            if existing:
                continue

            cur = await conn.execute(
                "INSERT INTO expenses (title, category_id, amount, expense_date, status, recurring, recurrence_type) "
                "VALUES (?, ?, ?, ?, ?, 1, 'monthly')",
                (row["title"], row["category_id"], row["amount"], next_date.isoformat(), row["status"]),
            )
            created.append({
                "id": cur.lastrowid,
                "title": row["title"],
                "amount": row["amount"],
                "expense_date": next_date.isoformat(),
            })

        await conn.commit()
        return created
