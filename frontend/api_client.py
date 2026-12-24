"""API client for Personal Expense Tracker frontend.

All backend communication goes through these functions using httpx with
connection pooling for better performance.
"""

from typing import Any, Dict, List, Optional, Tuple
import httpx

BASE_URL = "http://127.0.0.1:8000"

# Shared HTTP client with connection pooling
_client: Optional[httpx.AsyncClient] = None


async def get_client() -> httpx.AsyncClient:
    """Get or create a shared HTTP client with connection pooling."""
    global _client
    if _client is None:
        _client = httpx.AsyncClient(
            timeout=httpx.Timeout(10.0),
            limits=httpx.Limits(max_keepalive_connections=20, max_connections=100),
        )
    return _client


async def close_client() -> None:
    """Close the HTTP client."""
    global _client
    if _client is not None:
        await _client.aclose()
        _client = None


async def _request(method: str, path: str, **kwargs) -> Tuple[Optional[Any], Optional[str]]:
    """Make an API request with error handling."""
    try:
        client = await get_client()
        r = await client.request(method, f"{BASE_URL}{path}", **kwargs)
        if r.status_code == 200 or r.status_code == 201:
            if r.headers.get("content-type", "").startswith("application/json"):
                return r.json(), None
            return r.text, None
        if r.status_code == 422:
            body = r.json()
            return None, body.get("error", {}).get("message", "Invalid input")
        if r.status_code == 404:
            body = r.json()
            return None, body.get("error", {}).get("message", "Not found")
        return None, f"Request failed: {r.status_code}"
    except httpx.ConnectError:
        return None, "API is not running"
    except httpx.RequestError as e:
        return None, f"API error: {e}"


# --- Health ---

async def health_check() -> Tuple[Optional[Dict], Optional[str]]:
    return await _request("GET", "/health")


# --- Categories ---

async def get_categories() -> Tuple[Optional[List[Dict]], Optional[str]]:
    return await _request("GET", "/categories")


async def create_category(name: str) -> Tuple[Optional[Dict], Optional[str]]:
    return await _request("POST", "/categories", json={"name": name})


async def delete_category(category_id: int) -> Tuple[None, Optional[str]]:
    return await _request("DELETE", f"/categories/{category_id}")


# --- Expenses ---

async def create_expense(
    title: str,
    category_id: int,
    amount: float,
    expense_date: str,
    status: str,
    recurring: bool = False,
    recurrence_type: Optional[str] = None,
) -> Tuple[Optional[Dict], Optional[str]]:
    return await _request(
        "POST",
        "/expenses",
        json={
            "title": title,
            "category_id": category_id,
            "amount": amount,
            "expense_date": expense_date,
            "status": status,
            "recurring": recurring,
            "recurrence_type": recurrence_type,
        },
    )


async def get_expenses(
    text: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    amount_min: Optional[float] = None,
    amount_max: Optional[float] = None,
    offset: int = 0,
    limit: int = 100,
) -> Tuple[Optional[List[Dict]], Optional[str]]:
    params: Dict[str, Any] = {}
    if text:
        params["text"] = text.strip()
    if category:
        params["category"] = category
    if status:
        params["status"] = status
    if date_from:
        params["date_from"] = date_from
    if date_to:
        params["date_to"] = date_to
    if amount_min is not None:
        params["amount_min"] = amount_min
    if amount_max is not None:
        params["amount_max"] = amount_max
    if offset:
        params["offset"] = offset
    if limit != 100:
        params["limit"] = limit
    return await _request("GET", "/expenses", params=params)


async def count_expenses(
    text: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    amount_min: Optional[float] = None,
    amount_max: Optional[float] = None,
) -> Tuple[Optional[int], Optional[str]]:
    params: Dict[str, Any] = {}
    if text:
        params["text"] = text.strip()
    if category:
        params["category"] = category
    if status:
        params["status"] = status
    if date_from:
        params["date_from"] = date_from
    if date_to:
        params["date_to"] = date_to
    if amount_min is not None:
        params["amount_min"] = amount_min
    if amount_max is not None:
        params["amount_max"] = amount_max
    return await _request("GET", "/expenses/count", params=params)


async def get_expense(expense_id: int) -> Tuple[Optional[Dict], Optional[str]]:
    return await _request("GET", f"/expenses/{expense_id}")


async def update_expense(
    expense_id: int,
    updates: Dict[str, Any],
) -> Tuple[Optional[Dict], Optional[str]]:
    return await _request("PUT", f"/expenses/{expense_id}", json=updates)


async def delete_expense(expense_id: int) -> Tuple[None, Optional[str]]:
    return await _request("DELETE", f"/expenses/{expense_id}")


# --- Summary ---

async def summary_status_counts() -> Tuple[Optional[Dict], Optional[str]]:
    return await _request("GET", "/summary/status-counts")


async def summary_monthly_by_category() -> Tuple[Optional[Dict], Optional[str]]:
    return await _request("GET", "/summary/monthly-by-category")


# --- Budgets ---

async def get_budgets() -> Tuple[Optional[List[Dict]], Optional[str]]:
    return await _request("GET", "/budgets")


async def create_budget(
    category_id: int,
    month: str,
    limit_amount: float,
) -> Tuple[Optional[Dict], Optional[str]]:
    return await _request(
        "POST",
        "/budgets",
        json={"category_id": category_id, "month": month, "limit_amount": limit_amount},
    )


async def update_budget(
    budget_id: int,
    limit_amount: float,
) -> Tuple[Optional[Dict], Optional[str]]:
    return await _request(
        "PUT",
        f"/budgets/{budget_id}",
        json={"limit_amount": limit_amount},
    )


async def delete_budget(budget_id: int) -> Tuple[None, Optional[str]]:
    return await _request("DELETE", f"/budgets/{budget_id}")


async def get_budget_spending(month: str) -> Tuple[Optional[Dict], Optional[str]]:
    return await _request("GET", f"/budgets/{month}/spending")


# --- Receipts ---

async def upload_receipt(
    expense_id: int,
    file_bytes: bytes,
    filename: str,
) -> Tuple[Optional[Dict], Optional[str]]:
    try:
        client = await get_client()
        files = {"file": (filename, file_bytes)}
        r = await client.post(f"{BASE_URL}/expenses/{expense_id}/receipt", files=files, timeout=30)
        if r.status_code == 201:
            return r.json(), None
        if r.status_code == 422:
            body = r.json()
            return None, body.get("error", {}).get("message", "Invalid receipt")
        return None, f"Failed to upload receipt: {r.status_code}"
    except httpx.RequestException as e:
        return None, str(e)


async def list_receipts(
    expense_id: int,
) -> Tuple[Optional[List[Dict]], Optional[str]]:
    return await _request("GET", f"/expenses/{expense_id}/receipts")


async def delete_receipt(
    receipt_id: int,
) -> Tuple[None, Optional[str]]:
    return await _request("DELETE", f"/receipts/{receipt_id}")


# --- Recurring ---

async def mark_recurring(
    expense_id: int,
    recurrence_type: str = "monthly",
) -> Tuple[Optional[Dict], Optional[str]]:
    return await _request(
        "POST",
        f"/expenses/{expense_id}/recurring",
        params={"recurrence_type": recurrence_type},
    )


async def generate_recurring() -> Tuple[Optional[Dict], Optional[str]]:
    return await _request("POST", "/expenses/recurring/generate")


# --- Settings ---

async def get_settings() -> Tuple[Optional[Dict], Optional[str]]:
    return await _request("GET", "/settings")


async def get_setting(key: str) -> Tuple[Optional[str], Optional[str]]:
    result, err = await _request("GET", f"/settings/{key}")
    if err:
        return None, err
    if result:
        return result.get("value"), None
    return None, None


async def set_setting(
    key: str,
    value: str,
) -> Tuple[None, Optional[str]]:
    return await _request("POST", f"/settings/{key}", params={"value": value})


async def delete_setting(
    key: str,
) -> Tuple[None, Optional[str]]:
    return await _request("DELETE", f"/settings/{key}")
