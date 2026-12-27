"""One function per page. No SQL or tax rules here: pages call the services."""

from datetime import date

import streamlit as st

from app.repositories import crud, queries
from app.services.payments import STATUSES, record_payment, search
from app.services.records import add, edit, remove
from app.services.tax import calculate_record
from app.ui.common import header, names, pick_record, read, rupees, save, show_balances
from app.ui.charts import dashboard_charts
from app.ui.style import collection_meter

TYPES = ("individual", "business")


def dashboard():
    header("Dashboard")
    items = read(search)
    paid = sum(i["paid_paisa"] for i in items)
    owed = sum(max(i["outstanding_paisa"] or 0, 0) for i in items)
    one, two, three, four = st.columns(4)
    one.metric(":material/group: Clients", len(names("clients")), border=True)
    two.metric(":material/savings: Collected", rupees(paid), border=True)
    three.metric(":material/pending_actions: Outstanding", rupees(owed), border=True)
    four.metric(":material/calculate: Need calculation", sum(i["needs_recalculation"] for i in items), border=True)
    collection_meter(paid, owed)
    dashboard_charts(items)
    st.subheader("Tax records")
    st.caption("Outstanding uses the last saved calculation for each record.")
    show_balances(items)


def clients():
    header("Clients")
    rows = [dict(r) for r in read(crud.list_all, "clients")]
    directory, adding, editing = st.tabs(["Directory", "Add client", "Edit or delete"])
    directory.dataframe(rows, hide_index=True, width="stretch")
    with adding, st.form("add_client", clear_on_submit=False):
        data = {"name": st.text_input("Name"),
                "client_type": st.selectbox("Type", TYPES),
                "email": st.text_input("Email (optional)")}
        if st.form_submit_button("Add client", type="primary"):
            save("Client added.", add, "clients", data)
    if not rows:
        return
    with editing:
        by_id = {r["id"]: r for r in rows}
        chosen = st.selectbox("Client", by_id, format_func=lambda i: f"#{i} {by_id[i]['name']}")
        old = by_id[chosen]
        with st.form(f"edit_{chosen}"):
            data = {"name": st.text_input("Name", old["name"]),
                    "client_type": st.selectbox("Type", TYPES, TYPES.index(old["client_type"])),
                    "email": st.text_input("Email", old["email"] or "")}
            if st.form_submit_button("Save changes"):
                save("Client updated.", edit, "clients", chosen, data)
            sure = st.checkbox("I want to delete this client")
            if st.form_submit_button("Delete"):
                if sure:
                    save("Client deleted.", remove, "clients", chosen)
                else:
                    st.warning("Tick the box to confirm.")


def tax_records():
    header("Tax records")
    client_names, categories = names("clients"), names("tax_categories")
    if not client_names or not categories:
        st.info("You need a client and a tax category first (run the sample data command).")
        return
    with st.form("add_record"):
        st.subheader("New tax record")
        data = {
            "client_id": st.selectbox("Client", client_names, format_func=client_names.get),
            "category_id": st.selectbox("Category", categories, format_func=categories.get),
            "tax_year": st.number_input("Tax year", 2000, 2100, 2027)}
        if st.form_submit_button("Create record"):
            save("Tax record created.", add, "tax_records", data)
    st.subheader("Income and deductions")
    item = pick_record()
    record_id = item["tax_record_id"]
    st.dataframe([{"Kind": r["kind"], "Description": r["description"],
                   "Amount": rupees(r["amount_paisa"])}
                  for r in read(crud.list_all, "financial_records")
                  if r["tax_record_id"] == record_id], hide_index=True, width="stretch")
    with st.form("add_entry", clear_on_submit=False):
        data = {"tax_record_id": record_id,
                "kind": st.selectbox("Kind", ("income", "deduction")),
                "description": st.text_input("Description"),
                "amount": st.text_input("Amount in rupees")}
        if st.form_submit_button("Add entry"):
            save("Entry added.", add, "financial_records", data)


def calculation():
    header("Tax calculation")
    item = pick_record()
    record_id = item["tax_record_id"]
    record = read(crud.get, "tax_records", record_id)
    taxable = read(queries.taxable_paisa, record_id)
    st.metric("Taxable income", rupees(taxable))
    st.write("**Demonstration slabs**")
    st.dataframe([{"From": rupees(s["lower_paisa"]),
                   "To": rupees(s["upper_paisa"]) if s["upper_paisa"] else "No limit",
                   "Rate": f"{s['rate_bps'] / 100:g}%"}
                  for s in read(queries.slabs, record["category_id"], record["tax_year"])],
                 hide_index=True, width="stretch")
    st.metric("Last saved tax due", rupees(item["tax_due_paisa"]))
    if item["needs_recalculation"]:
        st.warning("Income or rates have changed, or tax was never calculated.")
    if st.button("Calculate and save", type="primary"):
        save("Tax calculated.", calculate_record, record_id)


def payments():
    header("Payments")
    item = pick_record()
    record_id = item["tax_record_id"]
    st.metric("Outstanding", rupees(item["outstanding_paisa"]))
    with st.form("payment", clear_on_submit=False):
        amount = st.text_input("Amount in rupees")
        paid_on = st.date_input("Paid on", date.today(), max_value=date.today())
        method = st.selectbox("Method", ("bank", "cash", "cheque"))
        if st.form_submit_button("Record payment"):
            save("Payment recorded.", record_payment, record_id, amount, paid_on, method)
    st.subheader("History")
    st.dataframe([{"Date": p["paid_on"], "Method": p["method"],
                   "Amount": rupees(p["amount_paisa"])}
                  for p in read(crud.list_all, "payments")
                  if p["tax_record_id"] == record_id], hide_index=True, width="stretch")


def reports():
    header("Reports")
    one, two, three = st.columns(3)
    name = one.text_input("Client name contains")
    year = two.number_input("Tax year (empty = all)", 2000, 2100, None)
    status = three.selectbox("Status", ("all", *STATUSES))
    show_balances(read(search, name, year, None if status == "all" else status))
