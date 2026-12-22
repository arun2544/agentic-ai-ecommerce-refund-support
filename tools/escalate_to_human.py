from langchain.tools import tool

from config import ledger

@tool
def escalate_to_human(reason: str, order_id: str = "") -> str:
    """Hand the case to a human support agent, for approvals or anything you cannot resolve."""
    ledger["escalations"].append({"order_id": order_id, "reason": reason})
    return "escalated to a human agent, ticket T-901"
