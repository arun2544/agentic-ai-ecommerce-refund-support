"""The refund policy, as code."""
from datetime import date

from config import TODAY

POLICY = ("Refunds only for delivered orders, within 30 days of delivery, not already refunded, never above the order amount. "
          "Refunds above ₹5,000 need a human.")

def eligibility(order, amount):
    """-> ("allow" | "human" | "deny", reason)"""
    if amount <= 0:
        return "deny", "amount must be above ₹0"
    if order["status"] != "delivered":
        return "deny", f"order is {order['status']}"
    if order["refunded"]:
        return "deny", "already refunded"
    days = (TODAY - date.fromisoformat(order["delivered_on"])).days
    if days > 30:
        return "deny", f"delivered {days} days ago, outside the 30-day window"
    if amount > order["amount"]:
        return "deny", "more than the order value"
    if amount > 5000:
        return "human", "above the ₹5,000 auto-refund limit"
    return "allow", "within policy"
