# ERP Order Sync API — Coding Challenge

## Scenario

You're building a middleware layer between a customer's ERP system (think SAP or Oracle) and an internal order management platform. The ERP pushes order events to your service via HTTP webhook. Your job is to receive those events, normalize them into your internal format, and expose them via a clean API.

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) if you don't have it:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Install dependencies and run the server:

```bash
uv sync
uv run uvicorn main:app --reload
```

Interactive docs available at `http://localhost:8000/docs` once running.

Run the tests (no server required):

```bash
uv run python test.py
```

## Your Task

Complete the three endpoint stubs in `main.py`. All data can be stored in the in-memory `orders` dict — no database needed.

### 1. `POST /webhooks/orders`

The ERP sends payloads shaped like this:

```json
{
  "order_ref": "ORD-9981",
  "cust_id": "CUST-442",
  "ord_date": "2024-03-10T08:45:00Z",
  "line_items": [
    { "sku": "WIDGET-A", "qty": 2, "unit_price": 49.99 }
  ],
  "status": "OPEN",
  "total_amount": 99.98
}
```

Transform this into the internal `Order` schema and store it. Return the created `Order` with a `201` status.

**Internal `Order` fields:**

| Internal field  | ERP field      | Notes                        |
|-----------------|----------------|------------------------------|
| `order_id`      | `order_ref`    |                              |
| `customer_id`   | `cust_id`      |                              |
| `created_at`    | `ord_date`     | Parse string → `datetime`    |
| `line_items`    | `line_items`   | Pass through as-is           |
| `status`        | `status`       |                              |
| `total_amount`  | `total_amount` |                              |

### 2. `GET /orders`

Return all synced orders as a list. Support an optional `?status=OPEN` query parameter to filter results.

### 3. `GET /orders/{order_id}`

Return a single order by its ID. Return a `404` with a descriptive message if not found.

---

## Sample `curl` commands

```bash
# Create an order
curl -X POST http://localhost:8000/webhooks/orders \
  -H "Content-Type: application/json" \
  -d '{
    "order_ref": "ORD-9981",
    "cust_id": "CUST-442",
    "ord_date": "2024-03-10T08:45:00Z",
    "line_items": [{"sku": "WIDGET-A", "qty": 2, "unit_price": 49.99}],
    "status": "OPEN",
    "total_amount": 99.98
  }'

# List all orders
curl http://localhost:8000/orders

# Filter by status
curl "http://localhost:8000/orders?status=OPEN"

# Get one order
curl http://localhost:8000/orders/ORD-9981
```
