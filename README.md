# Tax Collector

A Python, SQLite, and Streamlit application for managing client tax obligations, exact-precision payment tracking, Pandas analytics, validated bulk imports, and CSV/XLSX/PDF reporting.

Built as a portfolio project demonstrating clean layered architecture, financial data integrity, security hygiene, and automated testing (46/46 `pytest` tests passing).

---

## Key Features

- **Exact Currency Precision:** All monetary values are validated with `Decimal` and stored as integer **paisa** (`1 PKR = 100 paisa`). Floating-point inputs are rejected in `app/services/validation.py` to prevent silent rounding drift.
- **Pandas Analytics & CLI Reporting:** Computes KPIs, collection rates, client-level balances, and payment-status breakdowns via `app/services/report.py` (usable both in the UI and from the CLI).
- **In-Memory Exports:** Generates **CSV**, multi-sheet **XLSX**, and styled **PDF** reports in memory (`io.BytesIO`) via `app/services/exports.py` with spreadsheet formula-injection sanitization.
- **Safe Bulk Imports:** Validates uploaded CSV/XLSX rows against required schemas and rejects in-file and database duplicates using deterministic SHA-256 fingerprints.
- **Automated Backups:** Timestamped SQLite backup script with automatic rotation (`scripts/backup_db.py`).
- **Interactive Dashboard:** Styled Streamlit interface with KPI cards, balance-by-client bar chart, payment status ring, and custom typography.

---

## Architecture

```text
Streamlit UI (app/ui/)
    └── Services (app/services/)
            ├── tax.py          # Tax calculations & recalculation flags
            ├── payments.py     # Payment logging & balance lookups
            ├── records.py      # Client financial record management
            ├── report.py       # Pandas analytics & CLI reporting
            ├── validation.py   # Decimal money checks & bulk import dedupe
            └── exports.py      # CSV, XLSX & PDF generation
                    └── Repositories (app/repositories/)
                            ├── crud.py
                            └── queries.py
                                    └── Database (app/database/)
                                            ├── connection.py
                                            ├── schema.sql
                                            ├── seed.py
                                            └── demo.py