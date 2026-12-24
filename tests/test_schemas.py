import pytest
from pydantic import ValidationError

from backend.schemas import CategoryCreate, CategoryOut, ExpenseCreate, ExpenseUpdate


def test_category_create_valid():
    c = CategoryCreate(name="Food")
    assert c.name == "Food"


def test_category_create_blank_rejected():
    with pytest.raises(ValidationError):
        CategoryCreate(name="")
    with pytest.raises(ValidationError):
        CategoryCreate(name="   ")


def test_expense_create_valid():
    e = ExpenseCreate(
        title="Coffee",
        category_id=1,
        amount="12.50",
        expense_date="2026-12-24",
        status="Planned",
    )
    assert e.title == "Coffee"
    assert e.category_id == 1
    assert e.amount == 12.50
    assert e.status == "Planned"


def test_expense_amount_must_be_positive():
    with pytest.raises(ValidationError):
        ExpenseCreate(title="T", category_id=1, amount="0", expense_date="2026-12-24")
    with pytest.raises(ValidationError):
        ExpenseCreate(title="T", category_id=1, amount="-5.00", expense_date="2026-12-24")


def test_expense_amount_max_two_decimals():
    with pytest.raises(ValidationError):
        ExpenseCreate(title="T", category_id=1, amount="12.345", expense_date="2026-12-24")


def test_expense_invalid_date_rejected():
    with pytest.raises(ValidationError):
        ExpenseCreate(title="T", category_id=1, amount="10.00", expense_date="2026-13-45")


def test_expense_status_only_planned_or_paid():
    with pytest.raises(ValidationError):
        ExpenseCreate(title="T", category_id=1, amount="10.00", expense_date="2026-12-24", status="Unknown")


def test_expense_title_blank_rejected():
    with pytest.raises(ValidationError):
        ExpenseCreate(title="", category_id=1, amount="10.00", expense_date="2026-12-24")


def test_expense_unknown_category_id_rejected_at_api_layer():
    # category_id must exist -- enforced by DB/crud, schema only checks gt=0
    e = ExpenseCreate(title="T", category_id=999, amount="10.00", expense_date="2026-12-24")
    assert e.category_id == 999


def test_expense_update_partial():
    u = ExpenseUpdate(status="Paid")
    assert u.status == "Paid"
    assert u.title is None


def test_expense_update_invalid_status():
    with pytest.raises(ValidationError):
        ExpenseUpdate(status="Maybe")
