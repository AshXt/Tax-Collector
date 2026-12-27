"""Read-only SQL used by the business logic."""

BALANCES = """
SELECT r.id AS tax_record_id, c.name AS client, t.name AS category, r.tax_year,
       k.tax_due_paisa,
       COALESCE((SELECT SUM(amount_paisa) FROM payments
                 WHERE tax_record_id = r.id), 0) AS paid_paisa
FROM tax_records r
JOIN clients c ON c.id = r.client_id
JOIN tax_categories t ON t.id = r.category_id
LEFT JOIN tax_calculations k ON k.id =
     (SELECT MAX(id) FROM tax_calculations WHERE tax_record_id = r.id)
WHERE c.name LIKE ? ESCAPE '!'
  AND (? IS NULL OR r.tax_year = ?)
  AND (? IS NULL OR r.id = ?)
ORDER BY c.name, r.tax_year
"""


def balances(connection, name="", tax_year=None, record_id=None):
    # Treat % and _ typed by a user as ordinary characters.
    for symbol in ("!", "%", "_"):
        name = name.replace(symbol, "!" + symbol)
    values = (f"%{name}%", tax_year, tax_year, record_id, record_id)
    return connection.execute(BALANCES, values).fetchall()


def taxable_paisa(connection, record_id):
    """Income minus deductions, never below zero. None if there are no entries."""
    total = connection.execute(
        "SELECT SUM(CASE kind WHEN 'income' THEN amount_paisa ELSE -amount_paisa END) "
        "FROM financial_records WHERE tax_record_id = ?", (record_id,)).fetchone()[0]
    return None if total is None else max(total, 0)


def slabs(connection, category_id, tax_year):
    return connection.execute(
        "SELECT lower_paisa, upper_paisa, rate_bps FROM tax_rates "
        "WHERE category_id = ? AND tax_year = ? ORDER BY lower_paisa",
        (category_id, tax_year)).fetchall()
