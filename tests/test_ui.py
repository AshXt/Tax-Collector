import pytest
from streamlit.testing.v1 import AppTest

from app.database.connection import connect, initialise_database
from app.database.seed import seed
from app.repositories import crud


@pytest.fixture
def path(tmp_path, monkeypatch):
    database = tmp_path / "ui.db"
    monkeypatch.setenv("DATABASE_PATH", str(database))
    initialise_database(database)
    with connect(database) as db:
        seed(db)
    return database


def page(name):
    def script(name):
        from app.ui import views
        getattr(views, name)()
    return AppTest.from_function(script, args=(name,), default_timeout=30).run()


@pytest.mark.parametrize("name", [
    "dashboard", "clients", "tax_records", "calculation", "payments", "reports"])
def test_page_loads(path, name):
    assert not page(name).exception


def click(app, label):
    next(b for b in app.button if b.label == label).click().run()


def test_add_client(path):
    app = page("clients")
    app.text_input[0].input("UI Client")
    click(app, "Add client")
    with connect(path) as db:
        assert len(crud.list_all(db, "clients")) == 3


def test_blank_name_shows_error(path):
    app = page("clients")
    click(app, "Add client")
    assert app.error


def test_calculate_then_pay(path):
    click(page("calculation"), "Calculate and save")
    app = page("payments")
    app.text_input[0].input("25000")
    click(app, "Record payment")
    assert not app.exception and not app.error
    with connect(path) as db:
        assert len(crud.list_all(db, "payments")) == 2


def test_entry_point_loads(path):
    assert not AppTest.from_file("../streamlit_app.py", default_timeout=30).run().exception
