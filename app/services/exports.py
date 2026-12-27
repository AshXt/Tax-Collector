"""Export analytics DataFrames to CSV, XLSX, and PDF bytes in memory."""

from __future__ import annotations

import io

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _sanitize_for_spreadsheet(df: pd.DataFrame) -> pd.DataFrame:
    """Neutralize spreadsheet formula injection in string columns."""
    out = df.copy()
    for col in out.select_dtypes(include=["object", "string"]).columns:
        out[col] = out[col].apply(
            lambda v: f"'{v}" if isinstance(v, str) and v.startswith(("=", "+", "-", "@")) else v
        )
    return out


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Export a single DataFrame as UTF-8 CSV bytes."""
    return _sanitize_for_spreadsheet(df).to_csv(index=False).encode("utf-8")


def to_xlsx_bytes(sheets: dict[str, pd.DataFrame]) -> bytes:
    """Export multiple DataFrames into one multi-sheet Excel workbook."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for name, df in sheets.items():
            safe_name = name[:31]
            _sanitize_for_spreadsheet(df).to_excel(writer, sheet_name=safe_name, index=False)
    return buf.getvalue()


def to_pdf_bytes(title: str, df: pd.DataFrame, max_rows: int = 100) -> bytes:
    """Export a DataFrame as a styled PDF table."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = [Paragraph(title, styles["Title"]), Spacer(1, 12)]

    preview = df.head(max_rows).fillna("").astype(str)
    data = [preview.columns.tolist()] + preview.values.tolist()
    table = Table(data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)
    return buf.getvalue()