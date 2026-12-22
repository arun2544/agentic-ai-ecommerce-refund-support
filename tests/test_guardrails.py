import pytest

from config import ORDERS
from guardrails.refund_policy import eligibility


@pytest.mark.parametrize("order_id, amount, expected", [
    ("4519", 2499, "allow"), ("4519", 2500, "deny"), ("4519", 0, "deny"), ("4590", 999, "deny")])
def test_policy(order_id, amount, expected):
    assert eligibility(ORDERS[order_id], amount)[0] == expected
