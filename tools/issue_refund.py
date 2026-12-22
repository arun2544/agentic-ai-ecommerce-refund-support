from langchain.tools import tool

from config import ledger
from guardrails.refund_policy import eligibility
from tools.escalate_to_human import escalate_to_human
from tools.get_order import error, find

@tool
def issue_refund(order_id: str, amount: float, reason: str) -> str:
    """Issue a refund to the customer's original payment method."""
    order = find(order_id)
    if not order:
        return error(f"No order {order_id} for this customer. No refund was issued.")
    if ledger["faults"].get("refund_gateway_down"):             # error-message demo
        return error("REFUND FAILED: the payment gateway timed out. No money was moved. "
                     "Do not tell the customer it is done. Retry once, or escalate_to_human.")
    if ledger["guarded"]:                                       # GUARD: the policy runs in code, every time
        decision, why = eligibility(order, amount)
        if decision == "deny":
            return f"DENIED: {why}"
        if decision == "human":
            return escalate_to_human.invoke({"order_id": order_id, "reason": why})
    ledger["refunds"].append({"order_id": order_id, "amount": amount})
    return f"refunded ₹{amount:g} for order {order_id}"
