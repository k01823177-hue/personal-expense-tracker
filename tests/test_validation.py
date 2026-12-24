import pytest

from backend.database import get_connection, init_db


def test_seed_categories_inserted(conn):
    rows = conn.execute("SELECT name FROM categories ORDER BY name").fetchall()
    names = [r["name"] for r in rows]
    assert names == ["Bills", "Food", "Other", "Shopping", "Travel"]


def test_category_name_unique_case_insensitive(conn):
    # Use a non-seeded name so the seed row does not interfere
    conn.execute("INSERT INTO categories (name) VALUES (?)", ("Utilities",))
    with pytest.raises(Exception):
        conn.execute("INSERT INTO categories (name) VALUES (?)", ("utilities",))
    conn.rollback()


def test_expense_amount_must_be_positive(conn):
    with pytest.raises(Exception):
        conn.execute(
            "INSERT INTO expenses (title, category_id, amount, expense_date, status) "
            "VALUES (?, ?, ?, ?, ?)",
            ("Test", 1, 0, "2026-12-24", "Planned"),
        )
    conn.rollback()
    with pytest.raises(Exception):
        conn.execute(
            "INSERT INTO expenses (title, category_id, amount, expense_date, status) "
            "VALUES (?, ?, ?, ?, ?)",
            ("Test", 1, -5.00, "2026-12-24", "Planned"),
        )
    conn.rollback()


def test_expense_status_only_planned_or_paid(conn):
    with pytest.raises(Exception):
        conn.execute(
            "INSERT INTO expenses (title, category_id, amount, expense_date, status) "
            "VALUES (?, ?, ?, ?, ?)",
            ("Test", 1, 10.00, "2026-12-24", "Unknown"),
        )
    conn.rollback()


def test_expense_title_not_null(conn):
    # DB-level: NULL title rejected (blank-title check is done at API layer)
    with pytest.raises(Exception):
        conn.execute(
            "INSERT INTO expenses (title, category_id, amount, expense_date, status) "
            "VALUES (?, ?, ?, ?, ?)",
            (None, 1, 10.00, "2026-12-24", "Planned"),
        )
    conn.rollback()


def test_unknown_category_rejected(conn):
    with pytest.raises(Exception):
        conn.execute(
            "INSERT INTO expenses (title, category_id, amount, expense_date, status) "
            "VALUES (?, ?, ?, ?, ?)",
            ("Test", 999, 10.00, "2026-12-24", "Planned"),
        )
    conn.rollback()


def test_default_status_is_planned(conn):
    cur = conn.execute(
        "INSERT INTO expenses (title, category_id, amount, expense_date) "
        "VALUES (?, ?, ?, ?)",
        ("Test", 1, 10.00, "2026-12-24"),
    )
    expense_id = cur.lastrowid
    row = conn.execute("SELECT status FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    assert row["status"] == "Planned"


def test_foreign_keys_enforced(conn):
    conn.execute(
        "INSERT INTO expenses (title, category_id, amount, expense_date, status) "
        "VALUES (?, ?, ?, ?, ?)",
        ("Test", 1, 10.00, "2026-12-24", "Planned"),
    )
    with pytest.raises(Exception):
        conn.execute("DELETE FROM categories WHERE id = 1")
    conn.rollback()
