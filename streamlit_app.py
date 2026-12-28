"""Web interface. Run with: python -m streamlit run streamlit_app.py"""

import streamlit as st

from app.database.connection import connect, initialise_database
from app.database.seed import seed
from app.repositories import crud
from app.services.tax import calculate_record
from app.ui import views
from app.ui.style import apply_style
from app.ui.common import settings

st.set_page_config(page_title="Tax Collector System", layout="wide")
apply_style()
path = settings().database_path
path.parent.mkdir(parents=True, exist_ok=True)
initialise_database(path)
with connect(path) as db:
    if seed(db):  # True only when demo data was just added to an empty database
        for record in crud.list_all(db, "tax_records"):
            calculate_record(db, record["id"])

st.sidebar.markdown("### Tax Collector")
page = st.navigation([
    st.Page(views.dashboard, title="Dashboard", icon=":material/dashboard:", default=True),
    st.Page(views.clients, title="Clients", icon=":material/group:"),
    st.Page(views.tax_records, title="Tax records", icon=":material/folder:"),
    st.Page(views.calculation, title="Tax calculation", icon=":material/calculate:"),
    st.Page(views.payments, title="Payments", icon=":material/payments:"),
    st.Page(views.reports, title="Reports", icon=":material/table_chart:"),
])
st.sidebar.caption("Demonstration tax rates only. Not tax advice.")
page.run()
