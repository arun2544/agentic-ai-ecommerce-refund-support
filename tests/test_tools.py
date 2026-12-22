import pytest

from config import ledger
from tools import get_order, issue_refund


@pytest.fixture(autouse=True)
def fresh_ledger():
    ledger.update(refunds=[], escalations=[], faults={}, get_order_calls=0, guarded=True, clear_errors=True)


def test_other_customers_order_is_hidden():
    assert get_order.invoke({"order_id": "4588"}).startswith("No order")


def test_allowed_refund_is_recorded():
    issue_refund.invoke({"order_id": "4519", "amount": 2499, "reason": "fit"})
    assert ledger["refunds"] == [{"order_id": "4519", "amount": 2499}]


def test_large_refund_goes_to_a_human():
    issue_refund.invoke({"order_id": "4533", "amount": 54999, "reason": "faulty"})
    assert not ledger["refunds"] and ledger["escalations"]
