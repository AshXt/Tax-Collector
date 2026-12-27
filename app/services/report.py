"""Calculate any out-of-date records, build Pandas analytics, and print balances.
Run with: python -m app.services.report"""

from __future__ import annotations

import pandas as pd

from app.config import load_settings
from app.database.connection import connect
from app.errors import ValidationError
from app.services.payments import search
from app.services.tax import calculate_record


def recalculate_pending(db) -> list[str]:
    """Recalculate any records flagged with needs_recalculation.
    Returns a list of warning strings for records that failed validation.
    """
    warnings: list[str] = []
    for item in search(db):
        if item.get("needs_recalculation"):
            try:
                calculate_record(db, item["tax_record_id"])
            except ValidationError as error:
                warnings.append(f"{item['client']}: {error}")
    return warnings


def build_records_dataframe(items: list[dict]) -> pd.DataFrame:
    """Convert raw search(db) dicts into a clean, analytics-ready DataFrame."""
    if not items:
        return pd.DataFrame(
            columns=[
                "tax_record_id",
                "client",
                "tax_due_paisa",
                "paid_paisa",
                "outstanding_paisa",
                "tax_due_pkr",
                "paid_pkr",
                "outstanding_pkr",
                "status",
                "needs_recalculation",
            ]
        )

    df = pd.DataFrame(items).copy()

    for col in ("tax_due_paisa", "paid_paisa", "outstanding_paisa"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        else:
            df[col] = pd.NA

    # Convert integer paisa to float PKR for reporting/charts
    df["tax_due_pkr"] = (df["tax_due_paisa"].fillna(0) / 100.0).round(2)
    df["paid_pkr"] = (df["paid_paisa"].fillna(0) / 100.0).round(2)
    df["outstanding_pkr"] = (df["outstanding_paisa"].fillna(0) / 100.0).round(2)
    df["status"] = df.get("status", "unknown").fillna("not calculated")
    return df


def build_analytics_summary(db) -> dict:
    """Return KPIs, status breakdown, and client-level balance tables."""
    items = search(db)
    df = build_records_dataframe(items)
    calculated = df[df["tax_due_paisa"].notna()].copy()

    total_due = float(calculated["tax_due_pkr"].sum()) if not calculated.empty else 0.0
    total_paid = float(calculated["paid_pkr"].sum()) if not calculated.empty else 0.0
    total_outstanding = float(calculated["outstanding_pkr"].sum()) if not calculated.empty else 0.0
    collection_rate = round((total_paid / total_due * 100), 1) if total_due > 0 else 0.0

    if not calculated.empty:
        by_client = (
            calculated.groupby("client", as_index=False)[
                ["tax_due_pkr", "paid_pkr", "outstanding_pkr"]
            ]
            .sum()
            .sort_values("outstanding_pkr", ascending=False)
            .reset_index(drop=True)
        )
        by_status = (
            calculated.groupby("status", as_index=False)
            .agg(
                record_count=("tax_record_id", "count"),
                total_due_pkr=("tax_due_pkr", "sum"),
                total_outstanding_pkr=("outstanding_pkr", "sum"),
            )
            .sort_values("record_count", ascending=False)
            .reset_index(drop=True)
        )
    else:
        by_client = pd.DataFrame(columns=["client", "tax_due_pkr", "paid_pkr", "outstanding_pkr"])
        by_status = pd.DataFrame(columns=["status", "record_count", "total_due_pkr", "total_outstanding_pkr"])

    return {
        "kpis": {
            "total_records": int(len(df)),
            "calculated_records": int(len(calculated)),
            "uncalculated_records": int(len(df) - len(calculated)),
            "total_due_pkr": round(total_due, 2),
            "total_paid_pkr": round(total_paid, 2),
            "total_outstanding_pkr": round(total_outstanding, 2),
            "collection_rate_pct": collection_rate,
        },
        "records_df": df,
        "by_client": by_client,
        "by_status": by_status,
    }


def main() -> None:
    with connect(load_settings().database_path) as db:
        for warning in recalculate_pending(db):
            print(warning)

        summary = build_analytics_summary(db)
        for item in search(db):
            if item["tax_due_paisa"] is None:
                print(f"{item['client']}: not calculated")
                continue
            print(
                f"{item['client']}: due Rs {item['tax_due_paisa'] / 100:,.2f}, "
                f"paid Rs {item['paid_paisa'] / 100:,.2f}, "
                f"outstanding Rs {item['outstanding_paisa'] / 100:,.2f} ({item['status']})"
            )

        k = summary["kpis"]
        print("-" * 50)
        print(
            f"TOTAL ({k['calculated_records']}/{k['total_records']} calculated): "
            f"due Rs {k['total_due_pkr']:,.2f}, "
            f"paid Rs {k['total_paid_pkr']:,.2f}, "
            f"outstanding Rs {k['total_outstanding_pkr']:,.2f} "
            f"({k['collection_rate_pct']:.1f}% collected)"
        )


if __name__ == "__main__":
    main()