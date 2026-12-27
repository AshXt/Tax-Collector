"""Fictional demo data. Run with: python -m app.database.seed"""

from app.config import load_settings
from app.database.connection import connect, initialise_database
from app.services.records import add


def seed(connection):
    """Add sample rows, only if there are no clients yet."""
    if connection.execute("SELECT 1 FROM clients").fetchone():
        return False
    salary = add(connection, "tax_categories", {"name": "Salary (demo)"})
    # Made-up slabs, not real tax rates: 0% to Rs 500,000, then 10%.
    for lower, upper, rate in ((0, 50_000_000, 0), (50_000_000, None, 1000)):
        add(connection, "tax_rates", {"category_id": salary, "tax_year": 2027,
            "lower_paisa": lower, "upper_paisa": upper, "rate_bps": rate})
    for name, income, paid in (("Demo Client A", "900000", "15000"),
                               ("Demo Client B", "1500000", None)):
        client = add(connection, "clients", {"name": name, "client_type": "individual"})
        record = add(connection, "tax_records",
                     {"client_id": client, "category_id": salary, "tax_year": 2027})
        add(connection, "financial_records", {"tax_record_id": record,
            "kind": "income", "description": "Annual salary", "amount": income})
        if paid:
            add(connection, "payments", {"tax_record_id": record, "amount": paid,
                "paid_on": "2026-09-15", "method": "bank"})
    return True


if __name__ == "__main__":
    path = load_settings().database_path
    path.parent.mkdir(parents=True, exist_ok=True)
    initialise_database(path)
    with connect(path) as db:
        print("Sample data added." if seed(db) else "Data already exists; nothing added.")
