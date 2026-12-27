"""Tax rules: progressive slabs.

Each rate applies only to the part of the income inside its band. The total is
rounded once, to the nearest paisa (half rounds up). Rates come from the
tax_rates table; the sample rates are demonstration values.
"""

import json

from app.errors import ValidationError
from app.repositories import crud, queries


def check_slabs(slabs):
    """Bands must start at zero, join up exactly, and end with no upper limit."""
    if not slabs:
        raise ValidationError("No tax rates are set for this category and year")
    expected_lower = 0
    for lower, upper, _rate in slabs:
        if expected_lower is None or lower != expected_lower:
            raise ValidationError("Tax slabs have a gap or an overlap")
        expected_lower = upper
    if expected_lower is not None:
        raise ValidationError("The last tax slab must have no upper limit")


def calculate_tax(taxable, slabs):
    """All money is in paisa. Uses whole numbers only, so no float errors."""
    check_slabs(slabs)
    if taxable < 0:
        raise ValidationError("Taxable amount cannot be negative")
    total = 0
    for lower, upper, rate_bps in slabs:
        top = taxable if upper is None else min(taxable, upper)
        total += max(top - lower, 0) * rate_bps
    return (total + 5000) // 10000  # divide by 10000 basis points, rounding


def calculate_record(connection, record_id):
    """Calculate one tax record and save the result as history."""
    record = crud.get(connection, "tax_records", record_id)
    if record is None:
        raise ValidationError("Tax record not found")
    taxable = queries.taxable_paisa(connection, record_id)
    if taxable is None:
        raise ValidationError("Add income before calculating tax")
    slabs = [tuple(row) for row in
             queries.slabs(connection, record["category_id"], record["tax_year"])]
    due = calculate_tax(taxable, slabs)
    connection.execute(
        "INSERT INTO tax_calculations (tax_record_id, taxable_paisa, tax_due_paisa, rates_used) "
        "VALUES (?, ?, ?, ?)", (record_id, taxable, due, json.dumps(slabs)))
    return due


def needs_recalculation(connection, record_id):
    """True if income or rates changed since the last saved calculation."""
    last = connection.execute(
        "SELECT taxable_paisa, rates_used FROM tax_calculations "
        "WHERE tax_record_id = ? ORDER BY id DESC LIMIT 1", (record_id,)).fetchone()
    if last is None:
        return True
    record = crud.get(connection, "tax_records", record_id)
    slabs = [list(row) for row in
             queries.slabs(connection, record["category_id"], record["tax_year"])]
    return ((queries.taxable_paisa(connection, record_id) or 0) != last["taxable_paisa"]
            or slabs != json.loads(last["rates_used"]))
