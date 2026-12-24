"""Database module for Personal Expense Tracker.

SQLite database (expenses.db) with PRAGMA foreign_keys=ON on every connection.
Tables: categories (seed: Food, Travel, Bills, Shopping, Other), expenses.
"""

import os
import sqlite3
from pathlib import Path

DB_PATH = Path(os.environ.get("EXPENSES_DB") or Path(__file__).resolve().parent.parent / "expenses.db")


def get_connection(db_path: str | Path = DB_PATH) -> sqlite3.Connection:
    """Open a connection to expenses.db with foreign keys enforced."""
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys=ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str | Path = DB_PATH) -> None:
    """Create tables and seed categories if they do not exist."""
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE COLLATE NOCASE
            );

            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                expense_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Planned' CHECK(status IN ('Planned', 'Paid')),
                FOREIGN KEY (category_id) REFERENCES categories(id)
            );

            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                month TEXT NOT NULL,
                limit_amount REAL NOT NULL CHECK(limit_amount > 0),
                UNIQUE(category_id, month),
                FOREIGN KEY (category_id) REFERENCES categories(id)
            );
            """
        )
        existing = conn.execute("SELECT COUNT(*) AS c FROM categories").fetchone()["c"]
        if existing == 0:
            conn.executemany(
                "INSERT INTO categories (name) VALUES (?)",
                [("Food",), ("Travel",), ("Bills",), ("Shopping",), ("Other",)],
            )
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized at", DB_PATH)
