"""Unit tests for Milestones 5 & 6 (analytics, validation, dedupe, exports)."""

from __future__ import annotations

import pandas as pd
import pytest

from app.errors import ValidationError
from app.services.exports import to_csv_bytes, to_pdf_bytes, to_xlsx_bytes
from app.services.report import build_records_dataframe
from app.services.validation import clean, make_dedupe_key, money_to_paisa, validate_import_df


def test_money_to_paisa_valid_and_rejections():
    assert money_to_paisa("1500.50") == 150050
    with pytest.raises(ValidationError):
        money_to_paisa(1500.50)  # float rejected
    with pytest.raises(ValidationError):
        money_to_paisa("10.123")  # > 2 decimals rejected
    with pytest.raises(ValidationError):
        money_to_paisa("-5.00")   # negative rejected


def test_build_records_dataframe_empty():
    df = build_records_dataframe([])
    assert df.empty
    assert {"tax_due_pkr", "paid_pkr", "outstanding_pkr"}.issubset(df.columns)


def test_build_records_dataframe_converts_paisa_to_pkr():
    df = build_records_dataframe(
        [
            {
                "tax_record_id": 1,
                "client": "Sapphire Consulting",
                "tax_due_paisa": 250000,
                "paid_paisa": 100000,
                "outstanding_paisa": 150000,
                "status": "partial",
                "needs_recalculation": False,
            }
        ]
    )
    assert df.loc[0, "tax_due_pkr"] == 2500.0
    assert df.loc[0, "paid_pkr"] == 1000.0
    assert df.loc[0, "outstanding_pkr"] == 1500.0


def test_validate_import_df_dedupes_and_rejects():
    raw = pd.DataFrame(
        [
            {"tax_record_id": "1", "amount": "500.00", "paid_on": "2026-10-01"},
            {"tax_record_id": "1", "amount": "500.00", "paid_on": "2026-10-01"},  # in-file dupe
            {"tax_record_id": "2", "amount": "bad", "paid_on": "2026-10-01"},     # invalid amount
        ]
    )
    existing = clean("payments", {"tax_record_id": "9", "amount": "100.00", "paid_on": "2026-09-01"})
    existing_keys = {make_dedupe_key("payments", existing)}

    valid, rejected = validate_import_df(
        "payments", raw, {"tax_record_id", "amount", "paid_on"}, existing_keys
    )
    assert len(valid) == 1
    assert len(rejected) == 2
    assert "Duplicate" in rejected.iloc[0]["reason"]


def test_exports_generate_bytes_and_sanitize_formulas():
    df = pd.DataFrame([{"client": "=SUM(A1:A2)", "tax_due_pkr": 1000.0}])
    csv_text = to_csv_bytes(df).decode("utf-8")
    assert "'=SUM(A1:A2)" in csv_text

    xlsx = to_xlsx_bytes({"Summary": df})
    assert len(xlsx) > 0

    pdf = to_pdf_bytes("Tax Report", df)
    assert pdf.startswith(b"%PDF")