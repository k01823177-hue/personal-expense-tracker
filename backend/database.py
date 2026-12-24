"""Database module for Personal Expense Tracker.

SQLite database (expenses.db) with async connection pooling and migration support.
Tables: categories (seed: Food, Travel, Bills, Shopping, Other), expenses.
"""

import asyncio
import sqlite3
import os
from pathlib import Path
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager

import aiosqlite

DB_PATH = Path(os.environ.get("EXPENSES_DB") or Path(__file__).resolve().parent.parent / "expenses.db")
RECEIPTS_DIR = Path(os.environ.get("RECEIPTS_DIR") or Path(__file__).resolve().parent.parent / "receipts")
RECEIPTS_DIR.mkdir(exist_ok=True)

# Connection pool for SQLite (serialized access)
_connection_pool: Optional[aiosqlite.Connection] = None
_pool_lock = asyncio.Lock()


async def get_connection(db_path: str | Path | None = None) -> aiosqlite.Connection:
    """Get or create an async SQLite connection with foreign keys enforced."""
    if db_path is None:
        db_path = Path(os.environ.get("EXPENSES_DB") or Path(__file__).resolve().parent.parent / "expenses.db")
    global _connection_pool
    async with _pool_lock:
        if _connection_pool is None:
            _connection_pool = await aiosqlite.connect(str(db_path))
            _connection_pool.row_factory = aiosqlite.Row
            await _connection_pool.execute("PRAGMA foreign_keys=ON")
            await _connection_pool.execute("PRAGMA journal_mode=WAL")
            await _connection_pool.execute("PRAGMA synchronous=NORMAL")
            await _connection_pool.execute("PRAGMA cache_size=-64000")  # 64MB cache
            await _connection_pool.execute("PRAGMA temp_store=MEMORY")
        return _connection_pool


@asynccontextmanager
async def get_connection_context(db_path: str | Path | None = None):
    """Context manager for database connections."""
    conn = await get_connection(db_path)
    try:
        yield conn
    finally:
        # Don't close - keep connection pooled
        pass


async def close_connection() -> None:
    """Close the database connection pool."""
    global _connection_pool
    async with _pool_lock:
        if _connection_pool is not None:
            await _connection_pool.close()
            _connection_pool = None


def get_connection_sync(db_path: str | Path | None = None) -> sqlite3.Connection:
    """Open a synchronous connection (for backward compatibility/tests)."""
    if db_path is None:
        db_path = Path(os.environ.get("EXPENSES_DB") or Path(__file__).resolve().parent.parent / "expenses.db")
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys=ON")
    conn.row_factory = sqlite3.Row
    return conn


async def init_db(db_path: str | Path = DB_PATH) -> None:
    """Create tables and seed categories if they do not exist."""
    async with get_connection_context(db_path) as conn:
        await conn.executescript(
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
                recurring INTEGER NOT NULL DEFAULT 0 CHECK(recurring IN (0, 1)),
                recurrence_type TEXT DEFAULT NULL CHECK(recurrence_type IN ('monthly', NULL)),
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

            CREATE TABLE IF NOT EXISTS receipts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                uploaded_at TEXT NOT NULL,
                FOREIGN KEY (expense_id) REFERENCES expenses(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS user_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        # Add recurring columns if they don't exist (for existing databases)
        try:
            await conn.execute("ALTER TABLE expenses ADD COLUMN recurring INTEGER NOT NULL DEFAULT 0 CHECK(recurring IN (0, 1))")
        except Exception:
            pass  # Column already exists
        try:
            await conn.execute("ALTER TABLE expenses ADD COLUMN recurrence_type TEXT DEFAULT NULL CHECK(recurrence_type IN ('monthly', NULL))")
        except Exception:
            pass  # Column already exists
        # Seed categories if empty
        existing = await conn.execute("SELECT COUNT(*) AS c FROM categories")
        count = (await existing.fetchone())["c"]
        if existing == 0:
            await conn.executemany(
                "INSERT INTO categories (name) VALUES (?)",
                [("Food",), ("Travel",), ("Bills",), ("Shopping",), ("Other",)],
            )
        await conn.commit()


def init_db_sync(db_path: str | Path | None = None) -> None:
    """Synchronous initialization (for tests)."""
    if db_path is None:
        db_path = Path(os.environ.get("EXPENSES_DB") or Path(__file__).resolve().parent.parent / "expenses.db")
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute("PRAGMA foreign_keys=ON")
        conn.row_factory = sqlite3.Row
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
                recurring INTEGER NOT NULL DEFAULT 0 CHECK(recurring IN (0, 1)),
                recurrence_type TEXT DEFAULT NULL CHECK(recurrence_type IN ('monthly', NULL)),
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

            CREATE TABLE IF NOT EXISTS receipts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                uploaded_at TEXT NOT NULL,
                FOREIGN KEY (expense_id) REFERENCES expenses(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS user_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        # Add recurring columns if they don't exist
        try:
            conn.execute("ALTER TABLE expenses ADD COLUMN recurring INTEGER NOT NULL DEFAULT 0 CHECK(recurring IN (0, 1))")
        except sqlite3.OperationalError:
            pass
        try:
            conn.execute("ALTER TABLE expenses ADD COLUMN recurrence_type TEXT DEFAULT NULL CHECK(recurrence_type IN ('monthly', NULL))")
        except sqlite3.OperationalError:
            pass
        # Seed categories if empty
        existing = conn.execute("SELECT COUNT(*) AS c FROM categories").fetchone()
        if existing[0] == 0:
            conn.executemany(
                "INSERT INTO categories (name) VALUES (?)",
                [("Food",), ("Travel",), ("Bills",), ("Shopping",), ("Other",)],
            )
        conn.commit()
    finally:
        conn.close()


async def get_setting(key: str, default: str = None) -> Optional[str]:
    """Get a setting value from the database."""
    async with get_connection_context(db_path) as conn:
        cursor = await conn.execute("SELECT value FROM user_settings WHERE key = ?", (key,))
        row = await cursor.fetchone()
        return row["value"] if row else default


async def set_setting(key: str, value: str) -> None:
    """Set a setting value in the database."""
    async with get_connection_context(db_path) as conn:
        await conn.execute(
            "INSERT INTO user_settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        await conn.commit()


async def get_all_settings() -> Dict[str, str]:
    """Get all settings as a dictionary."""
    async with get_connection_context(db_path) as conn:
        cursor = await conn.execute("SELECT key, value FROM user_settings")
        rows = await cursor.fetchall()
        return {row["key"]: row["value"] for row in rows}


async def close_db() -> None:
    """Close the database connection pool."""
    await close_connection()
