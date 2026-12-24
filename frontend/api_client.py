"""API client for Personal Expense Tracker frontend.

All backend communication goes through these functions. No direct database access.
"""

from typing import Any, Dict, List, Optional, Tuple
import requests

BASE_URL = "http://127.0.0.1:8000"


def _api_error(message: str) -> Tuple[None, str]:
    return None, message


def health_check() -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.get(f"{BASE_URL}/health", timeout=3)
        if r.status_code == 200:
            return r.json(), None
        return None, f"API returned status {r.status_code}"
    except requests.exceptions.ConnectionError:
        return None, "API is not running"
    except requests.exceptions.RequestException as e:
        return None, f"API error: {e}"


def get_categories() -> Tuple[Optional[List[Dict]], Optional[str]]:
    try:
        r = requests.get(f"{BASE_URL}/categories", timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"Failed to load categories: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def create_category(name: str) -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.post(f"{BASE_URL}/categories", json={"name": name}, timeout=10)
        if r.status_code == 201:
            return r.json(), None
        if r.status_code == 422:
            body = r.json()
            return None, body.get("error", {}).get("message", "Invalid category")
        return None, f"Failed to create category: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def create_expense(title: str, category_id: int, amount: float,
                   expense_date: str, status: str,
                   recurring: bool = False,
                   recurrence_type: Optional[str] = None) -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.post(f"{BASE_URL}/expenses", json={
            "title": title,
            "category_id": category_id,
            "amount": amount,
            "expense_date": expense_date,
            "status": status,
            "recurring": recurring,
            "recurrence_type": recurrence_type,
        }, timeout=10)
        if r.status_code == 201:
            return r.json(), None
        if r.status_code == 422:
            body = r.json()
            return None, body.get("error", {}).get("message", "Invalid expense")
        if r.status_code == 404:
            body = r.json()
            return None, body.get("error", {}).get("message", "Category not found")
        return None, f"Failed to create expense: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def get_expenses(text: Optional[str] = None, category: Optional[str] = None,
                 status: Optional[str] = None, date_from: Optional[str] = None,
                 date_to: Optional[str] = None,
                 amount_min: Optional[float] = None,
                 amount_max: Optional[float] = None
                 ) -> Tuple[Optional[List[Dict]], Optional[str]]:
    params: Dict[str, Any] = {}
    if text: params["text"] = text
    if category: params["category"] = category
    if status: params["status"] = status
    if date_from: params["date_from"] = date_from
    if date_to: params["date_to"] = date_to
    if amount_min is not None: params["amount_min"] = amount_min
    if amount_max is not None: params["amount_max"] = amount_max
    try:
        r = requests.get(f"{BASE_URL}/expenses", params=params, timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"Failed to load expenses: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def get_expense(expense_id: int) -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.get(f"{BASE_URL}/expenses/{expense_id}", timeout=10)
        if r.status_code == 200:
            return r.json(), None
        if r.status_code == 404:
            return None, "Expense not found"
        return None, f"Failed to load expense: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def update_expense(expense_id: int, fields: Dict[str, Any]) -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.put(f"{BASE_URL}/expenses/{expense_id}", json=fields, timeout=10)
        if r.status_code == 200:
            return r.json(), None
        if r.status_code == 404:
            return None, "Expense not found"
        if r.status_code == 422:
            body = r.json()
            return None, body.get("error", {}).get("message", "Invalid update")
        return None, f"Failed to update expense: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def delete_expense(expense_id: int) -> Tuple[bool, Optional[str]]:
    try:
        r = requests.delete(f"{BASE_URL}/expenses/{expense_id}", timeout=10)
        if r.status_code == 204:
            return True, None
        if r.status_code == 404:
            return False, "Expense not found"
        return False, f"Failed to delete expense: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return False, str(e)


def get_status_counts() -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.get(f"{BASE_URL}/summary/status-counts", timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"Failed to load status counts: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def get_monthly_by_category() -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.get(f"{BASE_URL}/summary/monthly-by-category", timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"Failed to load monthly totals: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


# --- Budgets ---


def get_budgets() -> Tuple[Optional[List[Dict]], Optional[str]]:
    try:
        r = requests.get(f"{BASE_URL}/budgets", timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"Failed to load budgets: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def create_budget(category_id: int, month: str, limit_amount: float) -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.post(f"{BASE_URL}/budgets", json={
            "category_id": category_id,
            "month": month,
            "limit_amount": limit_amount,
        }, timeout=10)
        if r.status_code == 201:
            return r.json(), None
        if r.status_code == 422:
            body = r.json()
            return None, body.get("error", {}).get("message", "Invalid budget")
        return None, f"Failed to create budget: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def update_budget(budget_id: int, limit_amount: float) -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.put(f"{BASE_URL}/budgets/{budget_id}", json={
            "limit_amount": limit_amount,
        }, timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"Failed to update budget: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def delete_budget(budget_id: int) -> Tuple[None, Optional[str]]:
    try:
        r = requests.delete(f"{BASE_URL}/budgets/{budget_id}", timeout=10)
        if r.status_code == 204:
            return None, None
        return None, f"Failed to delete budget: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def get_budget_spending(month: str) -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.get(f"{BASE_URL}/budgets/{month}/spending", timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"Failed to load budget spending: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


# --- Receipts ---


def upload_receipt(expense_id: int, file_bytes: bytes, filename: str) -> Tuple[Optional[Dict], Optional[str]]:
    try:
        files = {"file": (filename, file_bytes)}
        r = requests.post(f"{BASE_URL}/expenses/{expense_id}/receipt", files=files, timeout=30)
        if r.status_code == 201:
            return r.json(), None
        if r.status_code == 422:
            body = r.json()
            return None, body.get("error", {}).get("message", "Invalid receipt")
        return None, f"Failed to upload receipt: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def list_receipts(expense_id: int) -> Tuple[Optional[List[Dict]], Optional[str]]:
    try:
        r = requests.get(f"{BASE_URL}/expenses/{expense_id}/receipts", timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"Failed to load receipts: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def delete_receipt(receipt_id: int) -> Tuple[None, Optional[str]]:
    try:
        r = requests.delete(f"{BASE_URL}/receipts/{receipt_id}", timeout=10)
        if r.status_code == 204:
            return None, None
        return None, f"Failed to delete receipt: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


# --- Recurring expenses ---


def mark_recurring(expense_id: int, recurrence_type: str = "monthly") -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.post(f"{BASE_URL}/expenses/{expense_id}/recurring", params={"recurrence_type": recurrence_type}, timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"Failed to mark recurring: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def generate_recurring() -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.post(f"{BASE_URL}/expenses/recurring/generate", timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"Failed to generate recurring: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


# --- Settings ---


def get_settings() -> Tuple[Optional[Dict], Optional[str]]:
    try:
        r = requests.get(f"{BASE_URL}/settings", timeout=10)
        if r.status_code == 200:
            return r.json(), None
        return None, f"Failed to load settings: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


def get_setting(key: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        r = requests.get(f"{BASE_URL}/settings/{key}", timeout=10)
        if r.status_code == 200:
            return r.json()["value"], None
        return None, None
    except requests.exceptions.RequestException:
        return None, None


def set_setting(key: str, value: str) -> Tuple[None, Optional[str]]:
    try:
        r = requests.post(f"{BASE_URL}/settings/{key}", params={"value": value}, timeout=10)
        if r.status_code == 200:
            return None, None
        return None, f"Failed to set setting: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)


# --- Import Expenses ---


def import_expenses(file_bytes: bytes, filename: str) -> Tuple[Optional[Dict], Optional[str]]:
    try:
        files = {"file": (filename, file_bytes)}
        r = requests.post(f"{BASE_URL}/expenses/import", files=files, timeout=30)
        if r.status_code == 200:
            return r.json(), None
        if r.status_code == 400:
            body = r.json()
            return None, body.get("error", {}).get("message", "Import failed")
        return None, f"Import failed: {r.status_code}"
    except requests.exceptions.RequestException as e:
        return None, str(e)
