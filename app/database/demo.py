"""Example SQL queries. Run with: python -m app.database.demo"""

from app.config import load_settings
from app.database.connection import connect

QUERIES = {
    "Clients and income (INNER JOIN, SUM)": """
        SELECT c.name, r.tax_year, SUM(f.amount_paisa) / 100.0 AS income_rs
        FROM clients c
        JOIN tax_records r ON r.client_id = c.id
        JOIN financial_records f ON f.tax_record_id = r.id AND f.kind = 'income'
        GROUP BY c.id, r.id
    """,
    "Payments per client, including none (LEFT JOIN)": """
        SELECT c.name, COALESCE(SUM(p.amount_paisa), 0) / 100.0 AS paid_rs
        FROM clients c
        LEFT JOIN tax_records r ON r.client_id = c.id
        LEFT JOIN payments p ON p.tax_record_id = r.id
        GROUP BY c.id
    """,
}

if __name__ == "__main__":
    with connect(load_settings().database_path) as db:
        for title, sql in QUERIES.items():
            print(f"\n{title}")
            for row in db.execute(sql):
                print(dict(row))
