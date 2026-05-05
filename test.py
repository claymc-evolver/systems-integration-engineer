"""
Run with:  python test.py
Requires the app dependencies installed (pip install -e .)
Does NOT require a running server — uses FastAPI's TestClient.
"""

from fastapi.testclient import TestClient
from main import app, orders

client = TestClient(app)

ERP_PAYLOAD = {
    "order_ref": "ORD-9981",
    "cust_id": "CUST-442",
    "ord_date": "2024-03-10T08:45:00Z",
    "line_items": [{"sku": "WIDGET-A", "qty": 2, "unit_price": 49.99}],
    "status": "OPEN",
    "total_amount": 99.98,
}


def reset():
    orders.clear()


def test_create_order_returns_201():
    reset()
    r = client.post("/webhooks/orders", json=ERP_PAYLOAD)
    assert r.status_code == 201, f"Expected 201, got {r.status_code}"
    print("PASS  create order returns 201")


def test_create_order_transforms_fields():
    reset()
    r = client.post("/webhooks/orders", json=ERP_PAYLOAD)
    body = r.json()

    assert body.get("order_id") == "ORD-9981", "order_ref should map to order_id"
    assert body.get("customer_id") == "CUST-442", "cust_id should map to customer_id"
    assert "created_at" in body, "ord_date should be present as created_at"
    assert body.get("total_amount") == 99.98
    print("PASS  field names are transformed correctly")


def test_create_order_parses_date():
    reset()
    r = client.post("/webhooks/orders", json=ERP_PAYLOAD)
    body = r.json()
    # created_at should be a parseable datetime string, not the raw ERP string
    from datetime import datetime
    try:
        datetime.fromisoformat(body["created_at"].replace("Z", "+00:00"))
    except (ValueError, KeyError):
        raise AssertionError(f"created_at is not a valid datetime: {body.get('created_at')}")
    print("PASS  ord_date is parsed into a datetime")


def test_list_orders_returns_all():
    reset()
    client.post("/webhooks/orders", json=ERP_PAYLOAD)
    second = {**ERP_PAYLOAD, "order_ref": "ORD-9982", "status": "CLOSED"}
    client.post("/webhooks/orders", json=second)

    r = client.get("/orders")
    assert r.status_code == 200
    assert len(r.json()) == 2, f"Expected 2 orders, got {len(r.json())}"
    print("PASS  list orders returns all stored orders")


def test_list_orders_filters_by_status():
    reset()
    client.post("/webhooks/orders", json=ERP_PAYLOAD)  # OPEN
    client.post("/webhooks/orders", json={**ERP_PAYLOAD, "order_ref": "ORD-9982", "status": "CLOSED"})

    r = client.get("/orders?status=OPEN")
    assert r.status_code == 200
    results = r.json()
    assert len(results) == 1, f"Expected 1 OPEN order, got {len(results)}"
    assert results[0]["status"] == "OPEN"
    print("PASS  status filter returns only matching orders")


def test_get_order_by_id():
    reset()
    client.post("/webhooks/orders", json=ERP_PAYLOAD)

    r = client.get("/orders/ORD-9981")
    assert r.status_code == 200
    assert r.json()["order_id"] == "ORD-9981"
    print("PASS  get order by id returns correct order")


def test_get_order_not_found_returns_404():
    reset()
    r = client.get("/orders/DOES-NOT-EXIST")
    assert r.status_code == 404, f"Expected 404, got {r.status_code}"
    print("PASS  missing order returns 404")


if __name__ == "__main__":
    tests = [
        test_create_order_returns_201,
        test_create_order_transforms_fields,
        test_create_order_parses_date,
        test_list_orders_returns_all,
        test_list_orders_filters_by_status,
        test_get_order_by_id,
        test_get_order_not_found_returns_404,
    ]

    passed = 0
    failed = 0
    for t in tests:
        try:
            t()
            passed += 1
        except AssertionError as e:
            print(f"FAIL  {t.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"ERROR {t.__name__}: {e}")
            failed += 1

    print(f"\n{passed}/{passed + failed} tests passed")
