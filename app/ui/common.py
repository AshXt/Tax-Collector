"""Helpers shared by every page."""

import streamlit as st

from app.config import load_settings
from app.database.connection import connect
from app.errors import ValidationError
from app.repositories import crud
from app.services.payments import search
from app.ui.art import banner


STATUS_MARKS = {"not calculated": "⚪", "unpaid": "🔴", "partly paid": "🟡",
                "paid": "🟢", "overpaid": "🔵"}


def settings():
    return load_settings()


def read(function, *args, **kwargs):
    with connect(settings().database_path) as db:
        return function(db, *args, **kwargs)


def save(message, function, *args):
    """Run a change, then refresh the page. Show a readable error if rejected."""
    try:
        read(function, *args)
    except ValidationError as error:
        st.error(str(error))
        return
    # Rerun only after the database block has closed, so the change is saved.
    st.session_state["flash"] = message
    st.rerun()


def header(title):
    banner(title)
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))


def names(table):
    """{id: name} for a drop-down list."""
    return {row["id"]: row["name"] for row in read(crud.list_all, table)}


def rupees(paisa):
    return "-" if paisa is None else f"Rs {paisa / 100:,.2f}"


def show_balances(items):
    if not items:
        st.info("No matching tax records.")
        return
    st.dataframe([{
        "Record": i["tax_record_id"], "Client": i["client"], "Category": i["category"],
        "Year": i["tax_year"], "Tax due": rupees(i["tax_due_paisa"]),
        "Paid": rupees(i["paid_paisa"]), "Outstanding": rupees(i["outstanding_paisa"]),
        "Status": STATUS_MARKS[i["status"]] + " " + i["status"].capitalize(),
        "Recalculate?": "Yes" if i["needs_recalculation"] else "No",
    } for i in items], hide_index=True, width="stretch")


def pick_record():
    items = read(search)
    if not items:
        st.info("Create a tax record first.")
        st.stop()
    labels = {i["tax_record_id"]:
              f"#{i['tax_record_id']} {i['client']} - {i['category']} {i['tax_year']}"
              for i in items}
    record_id = st.selectbox("Tax record", labels, format_func=labels.get)
    return next(i for i in items if i["tax_record_id"] == record_id)
