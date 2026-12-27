"""Payments, outstanding balances and searching."""

from app.errors import ValidationError
from app.repositories import queries
from app.services.records import add
from app.services.tax import needs_recalculation
from app.services.validation import money_to_paisa

STATUSES = ("not calculated", "unpaid", "partly paid", "paid", "overpaid")


def _status(due, paid):
    if due is None:
        return "not calculated"
    if paid > due:
        return "overpaid"
    if paid == due:
        return "paid"
    return "partly paid" if paid else "unpaid"


def search(connection, name="", tax_year=None, status=None, record_id=None):
    if status is not None and status not in STATUSES:
        raise ValidationError(f"Status must be one of {STATUSES}")
    results = []
    for row in queries.balances(connection, name.strip(), tax_year, record_id):
        item = dict(row)
        due, paid = item["tax_due_paisa"], item["paid_paisa"]
        item["outstanding_paisa"] = None if due is None else due - paid
        item["status"] = _status(due, paid)
        item["needs_recalculation"] = needs_recalculation(connection, item["tax_record_id"])
        if status is None or item["status"] == status:
            results.append(item)
    return results


def record_payment(connection, record_id, amount, paid_on, method):
    """Accept a payment only if it fits within an up-to-date balance."""
    if not connection.in_transaction:
        connection.execute("BEGIN IMMEDIATE")  # stops two payments racing each other
    found = search(connection, record_id=record_id)
    if not found:
        raise ValidationError("Tax record not found")
    if found[0]["needs_recalculation"]:
        raise ValidationError("Calculate the tax again before taking a payment")
    if money_to_paisa(amount) > found[0]["outstanding_paisa"]:
        raise ValidationError("Payment is larger than the outstanding balance")
    return add(connection, "payments", {"tax_record_id": record_id, "amount": amount,
                                        "paid_on": paid_on, "method": method})
