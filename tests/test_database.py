import sqlite3

import pytest

from app.database.connection import connect, initialise_database
from app.database.seed import seed
from app.errors import ValidationError
from app.repositories import crud
from app.services.records import add, edit
from app.services.validation import money_to_paisa


@pytest.fixture
def db(tmp_path):
    """A fresh, seeded database for every test."""
    path = tmp_path / "test.db"
    initialise_database(path)
    with connect(path) as connection:
        seed(connection)
        yield connection


def test_create_read_update_delete(db):
    new_id = add(db, "clients", {"name": " Test ", "client_type": "business"})
    assert crud.get(db, "clients", new_id)["name"] == "Test"
    assert edit(db, "clients", new_id, {"name": "Renamed"})
    assert crud.delete(db, "clients", new_id)
    assert crud.get(db, "clients", new_id) is None


@pytest.mark.parametrize("table,data", [
    ("clients", {"name": "  ", "client_type": "individual"}),
    ("clients", {"name": "X", "client_type": "alien"}),
    ("tax_records", {"client_id": 999, "category_id": 1, "tax_year": 2027}),
    ("tax_records", {"client_id": 1, "category_id": 1, "tax_year": 2027}),
    ("payments", {"tax_record_id": 1, "amount": "-5", "paid_on": "2026-01-01", "method": "cash"}),
    ("payments", {"tax_record_id": 1, "amount": "5", "paid_on": "2026-02-30", "method": "cash"}),
])
def test_bad_data_is_rejected(db, table, data):
    with pytest.raises(ValidationError):
        add(db, table, data)


@pytest.mark.parametrize("value", ["abc", "0", "1.005", "NaN", "Infinity", 10.5])
def test_bad_money_is_rejected(value):
    with pytest.raises(ValidationError):
        money_to_paisa(value)


def test_database_itself_rejects_fractional_paisa(db):
    with pytest.raises(sqlite3.IntegrityError):
        crud.create(db, "payments", {"tax_record_id": 1, "amount_paisa": 1.5,
                                     "paid_on": "2026-01-01", "method": "cash"})


def test_client_with_records_cannot_be_deleted(db):
    with pytest.raises(sqlite3.IntegrityError):
        crud.delete(db, "clients", 1)


def test_unknown_column_is_rejected(db):
    with pytest.raises(ValueError):
        crud.create(db, "clients", {"name; DROP TABLE clients": "x"})


def test_failed_transaction_is_rolled_back(tmp_path):
    path = tmp_path / "rollback.db"
    initialise_database(path)
    with pytest.raises(RuntimeError):
        with connect(path) as db:
            add(db, "clients", {"name": "Temp", "client_type": "individual"})
            raise RuntimeError("simulated failure")
    with connect(path) as db:
        assert crud.list_all(db, "clients") == []
