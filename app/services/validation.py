"""Checks data before it reaches the database, with readable messages."""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
import hashlib

import pandas as pd

from app.errors import ValidationError


def money_to_paisa(value):
    """Turn '1500.50' (rupees) into 150050 (paisa). Never rounds silently."""
    if isinstance(value, float):
        raise ValidationError("Enter money as text, such as '1500.50', not a float")
    try:
        amount = Decimal(str(value).strip())
    except InvalidOperation:
        raise ValidationError(f"Not a number: {value!r}") from None
    if not amount.is_finite() or not 0 < amount <= Decimal("1000000000000"):
        raise ValidationError("Amount must be above zero and at most 1 trillion")
    if amount != amount.quantize(Decimal("0.01")):
        raise ValidationError("Use at most two decimal places")
    return int(amount * 100)


def clean(table, data):
    """Return a checked copy of the data."""
    result = dict(data)
    for field in ("name", "description"):
        if field in result:
            result[field] = str(result[field] or "").strip()
            if not result[field]:
                raise ValidationError(f"{field} is required")
    if "email" in result:
        email = str(result["email"] or "").strip().lower()
        if email and "@" not in email:
            raise ValidationError("Email address is not valid")
        result["email"] = email or None
    if table in ("payments", "financial_records") and "amount" in result:
        result["amount_paisa"] = money_to_paisa(result.pop("amount"))
    if "paid_on" in result:
        try:
            paid_on = date.fromisoformat(str(result["paid_on"]))
        except ValueError:
            raise ValidationError("Date must be a real date as YYYY-MM-DD") from None
        if paid_on > date.today():
            raise ValidationError("Payment date cannot be in the future")
        result["paid_on"] = paid_on.isoformat()
    return result


def make_dedupe_key(table: str, row: dict) -> str:
    """Build a deterministic SHA-256 fingerprint for deduplication."""
    if table == "payments":
        raw = f"{row.get('tax_record_id', '')}|{row.get('paid_on', '')}|{row.get('amount_paisa', '')}"
    elif table == "financial_records":
        raw = f"{row.get('name', '').lower()}|{row.get('description', '').lower()}|{row.get('amount_paisa', '')}"
    else:
        raw = "|".join(f"{k}={row.get(k, '')}" for k in sorted(row.keys()))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def validate_import_df(
    table: str,
    df: pd.DataFrame,
    required_columns: set[str],
    existing_keys: set[str] | None = None,
) -> tuple[list[dict], pd.DataFrame]:
    """Validate and deduplicate an uploaded CSV/XLSX DataFrame row by row.

    Returns (valid_rows, rejected_df) where rejected_df includes row_number and reason.
    """
    missing = required_columns - set(df.columns)
    if missing:
        raise ValidationError(f"Missing required columns: {', '.join(sorted(missing))}")

    seen_keys = set(existing_keys or ())
    valid_rows: list[dict] = []
    rejected_rows: list[dict] = []

    for idx, raw_row in df.iterrows():
        row_dict = {
            k: (None if pd.isna(v) else str(v).strip())
            for k, v in raw_row.to_dict().items()
        }
        try:
            cleaned = clean(table, row_dict)
            key = make_dedupe_key(table, cleaned)
            if key in seen_keys:
                rejected_rows.append(
                    {
                        **row_dict,
                        "row_number": idx + 2,
                        "reason": "Duplicate row (in file or database)",
                    }
                )
                continue
            seen_keys.add(key)
            cleaned["dedupe_key"] = key
            valid_rows.append(cleaned)
        except ValidationError as error:
            rejected_rows.append({**row_dict, "row_number": idx + 2, "reason": str(error)})

    return valid_rows, pd.DataFrame(rejected_rows)