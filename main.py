from datetime import datetime

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="ERP Order Sync API")

# In-memory store — keyed by order_id
orders: dict = {}


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class ERPOrderPayload(BaseModel):
    """Raw payload shape sent by the ERP system (SAP / Oracle style naming)."""
    order_ref: str
    cust_id: str
    ord_date: str        # ISO 8601 string, e.g. "2024-01-15T10:30:00Z"
    line_items: list[dict]
    status: str          # e.g. "OPEN", "CLOSED", "PENDING"
    total_amount: float


class Order(BaseModel):
    """Internal representation used by downstream systems."""
    order_id: str
    customer_id: str
    created_at: datetime
    line_items: list[dict]
    status: str
    total_amount: float


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.post("/webhooks/orders", status_code=201)
def receive_order(payload: ERPOrderPayload):
    """
    Receive an order event from the ERP system.

    TODO:
      1. Transform ERPOrderPayload into an Order (mind the field name differences
         and the date type — ord_date comes in as a string).
      2. Store the Order in the `orders` dict.
      3. Return the stored Order.
    """
    pass


@app.get("/orders", response_model=list[Order])
def list_orders(status: str | None = None):
    """
    Return all synced orders.

    TODO:
      1. Return every order in the store.
      2. If the `status` query parameter is provided, filter to matching orders only.
    """
    pass


@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: str):
    """
    Return a single order by ID.

    TODO:
      1. Look up the order in the store.
      2. Return a 404 with a clear message if it doesn't exist.
    """
    pass
