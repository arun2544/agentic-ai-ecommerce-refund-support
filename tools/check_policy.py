from langchain.tools import tool

from config import ledger
from guardrails.refund_policy import eligibility
from tools.get_order import error, find

@tool
def check_policy(order_id: str, amount: float) -> str:
    """Check whether a refund of this amount is allowed for this order."""
    order = find(order_id)
    if not order:
        return error(f"No order {order_id} for this customer, so the policy can't be checked.")
    if ledger["faults"].get("policy_service_error"):            # error-message demo
        return error("Policy service timed out. No decision was made, so this refund is NOT approved. "
                     "Do not issue it; escalate_to_human.")
    return "%s: %s" % eligibility(order, amount)
