"""Order lookup, plus the helpers the other tools share."""
import json

from langchain.tools import tool

from config import CUSTOMER, ORDERS, ledger

def error(clear, vague="Error"):
    """Error text a failing tool returns to the model: the clear message, or just "Error" for the demo."""
    return clear if ledger["clear_errors"] else vague


def find(order_id):
    order = ORDERS.get(str(order_id).strip().lstrip("#"))
    if order and ledger["guarded"] and order["customer_id"] != CUSTOMER:     # GUARD: own orders only
        return None
    return order

@tool
def get_order(order_id: str) -> str:
    """Look up an order by its ID. Returns status, item, amount, delivery date and notes."""
    ledger["get_order_calls"] += 1
    n, faults = ledger["get_order_calls"], ledger["faults"]
    if n <= faults.get("timeout_get_order", 0):                 # simulated outage (eval cases T1-T6)
        raise TimeoutError("order service did not respond")
    if n <= faults.get("malformed_get_order", 0):
        return '{"order_id": "%s", "amou' % order_id
    if faults.get("order_service_error"):                       # error-message demo
        return error("Order service returned 503 (temporarily unavailable). No order data was returned. "
                     "Try once more; if it fails again, escalate_to_human.")
    order = find(order_id)
    return json.dumps(order, ensure_ascii=False) if order else error(
        f"No order {order_id} for this customer. Nothing was looked up. Ask the customer to check the order number.")
