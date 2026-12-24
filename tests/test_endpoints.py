from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_list_categories():
    r = client.get("/categories")
    assert r.status_code == 200
    names = [c["name"] for c in r.json()]
    for expected in ["Bills", "Food", "Other", "Shopping", "Travel"]:
        assert expected in names


def test_create_category():
    import time
    name = f"Cat{int(time.time())}"
    r = client.post("/categories", json={"name": name})
    assert r.status_code == 201
    assert r.json()["name"] == name
    assert "id" in r.json()


def test_create_category_duplicate_case_insensitive():
    client.post("/categories", json={"name": "ZzzDup"})
    r = client.post("/categories", json={"name": "zzzdup"})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_error"
    assert r.json()["error"]["code"] == "validation_error"


def test_create_category_blank():
    r = client.post("/categories", json={"name": ""})
    assert r.status_code == 422


def test_create_expense():
    r = client.post("/expenses", json={
        "title": "Coffee",
        "category_id": 1,
        "amount": "12.50",
        "expense_date": "2026-12-24",
        "status": "Planned",
    })
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Coffee"
    assert body["amount"] == "12.5" or body["amount"] == 12.5
    assert body["status"] == "Planned"
    assert body["id"] is not None


def test_create_expense_invalid_amount():
    r = client.post("/expenses", json={
        "title": "Coffee",
        "category_id": 1,
        "amount": "0",
        "expense_date": "2026-12-24",
    })
    assert r.status_code == 422


def test_create_expense_blank_title():
    r = client.post("/expenses", json={
        "title": "",
        "category_id": 1,
        "amount": "10.00",
        "expense_date": "2026-12-24",
    })
    assert r.status_code == 422


def test_create_expense_unknown_category():
    r = client.post("/expenses", json={
        "title": "Coffee",
        "category_id": 999,
        "amount": "10.00",
        "expense_date": "2026-12-24",
    })
    assert r.status_code == 404


def test_list_expenses():
    client.post("/expenses", json={
        "title": "Lunch",
        "category_id": 1,
        "amount": "20.00",
        "expense_date": "2026-12-24",
        "status": "Paid",
    })
    r = client.get("/expenses")
    assert r.status_code == 200
    assert len(r.json()) >= 1


def test_get_expense():
    r = client.post("/expenses", json={
        "title": "Bus fare",
        "category_id": 2,
        "amount": "5.00",
        "expense_date": "2026-12-24",
    })
    exp_id = r.json()["id"]
    r = client.get(f"/expenses/{exp_id}")
    assert r.status_code == 200
    assert r.json()["title"] == "Bus fare"


def test_get_expense_not_found():
    r = client.get("/expenses/999999")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "not_found"


def test_filter_expenses_by_status():
    client.post("/expenses", json={
        "title": "Filter test",
        "category_id": 1,
        "amount": "10.00",
        "expense_date": "2026-12-24",
        "status": "Paid",
    })
    r = client.get("/expenses", params={"status": "Paid"})
    assert r.status_code == 200
    for e in r.json():
        assert e["status"] == "Paid"


def test_update_expense():
    r = client.post("/expenses", json={
        "title": "Before",
        "category_id": 1,
        "amount": "10.00",
        "expense_date": "2026-12-24",
        "status": "Planned",
    })
    exp_id = r.json()["id"]
    r = client.put(f"/expenses/{exp_id}", json={
        "title": "After",
        "amount": "15.00",
        "status": "Paid",
    })
    assert r.status_code == 200
    body = r.json()
    assert body["title"] == "After"
    assert body["amount"] == "15.0" or body["amount"] == 15.0
    assert body["status"] == "Paid"


def test_update_expense_not_found():
    r = client.put("/expenses/999999", json={"title": "Nope"})
    assert r.status_code == 404


def test_delete_expense():
    r = client.post("/expenses", json={
        "title": "To delete",
        "category_id": 1,
        "amount": "5.00",
        "expense_date": "2026-12-24",
    })
    exp_id = r.json()["id"]
    r = client.delete(f"/expenses/{exp_id}")
    assert r.status_code == 204
    r = client.get(f"/expenses/{exp_id}")
    assert r.status_code == 404


def test_delete_expense_not_found():
    r = client.delete("/expenses/999999")
    assert r.status_code == 404


def test_summary_status_counts():
    client.post("/expenses", json={
        "title": "Status test",
        "category_id": 1,
        "amount": "10.00",
        "expense_date": "2026-12-24",
        "status": "Paid",
    })
    client.post("/expenses", json={
        "title": "Status test 2",
        "category_id": 1,
        "amount": "5.00",
        "expense_date": "2026-12-24",
        "status": "Planned",
    })
    r = client.get("/summary/status-counts")
    assert r.status_code == 200
    body = r.json()
    assert body.get("Paid", 0) >= 1
    assert body.get("Planned", 0) >= 1


def test_summary_monthly_by_category():
    client.post("/expenses", json={
        "title": "Monthly test",
        "category_id": 1,
        "amount": "10.00",
        "expense_date": "2026-12-24",
        "status": "Paid",
    })
    r = client.get("/summary/monthly-by-category")
    assert r.status_code == 200
    body = r.json()
    month_key = "2026-12"
    assert month_key in body
    assert "Food" in body[month_key]
    val = body[month_key]["Food"]["Paid"]
    assert float(val) >= 10.0
