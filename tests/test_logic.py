import pytest

from app.database.connection import connect, initialise_database
from app.database.seed import seed
from app.errors import ValidationError
from app.services.payments import record_payment, search
from app.services.records import add
from app.services.tax import calculate_record, calculate_tax

SLABS = [(0, 1000, 0), (1000, 2000, 1000), (2000, None, 2000)]


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "test.db"
    initialise_database(path)
    with connect(path) as connection:
        seed(connection)
        yield connection


@pytest.mark.parametrize("taxable,expected", [
    (0, 0), (1000, 0), (1005, 1), (2000, 100), (3000, 300)])
def test_slab_boundaries_and_rounding(taxable, expected):
    assert calculate_tax(taxable, SLABS) == expected


@pytest.mark.parametrize("slabs", [
    [], [(100, None, 0)], [(0, 1000, 0)],
    [(0, 1000, 0), (900, None, 1)], [(0, None, 0), (1000, None, 1)]])
def test_broken_slabs_are_rejected(slabs):
    with pytest.raises(ValidationError):
        calculate_tax(5000, slabs)


def test_calculation_payment_and_balance(db):
    assert calculate_record(db, 1) == 4_000_000  # Rs 40,000
    record_payment(db, 1, "25000", "2026-10-01", "cash")
    item = search(db, record_id=1)[0]
    assert (item["outstanding_paisa"], item["status"]) == (0, "paid")


def test_overpayment_and_uncalculated_payment_are_rejected(db):
    with pytest.raises(ValidationError):
        record_payment(db, 1, "1", "2026-10-01", "cash")
    calculate_record(db, 1)
    with pytest.raises(ValidationError):
        record_payment(db, 1, "25000.01", "2026-10-01", "cash")


def test_new_income_requires_recalculation(db):
    calculate_record(db, 1)
    add(db, "financial_records", {"tax_record_id": 1, "kind": "income",
                                  "description": "Bonus", "amount": "1000"})
    assert search(db, record_id=1)[0]["needs_recalculation"]
    with pytest.raises(ValidationError):
        record_payment(db, 1, "10", "2026-10-01", "cash")


def test_search_and_filters(db):
    calculate_record(db, 1)
    assert [i["client"] for i in search(db, name="client a")] == ["Demo Client A"]
    assert [i["client"] for i in search(db, status="not calculated")] == ["Demo Client B"]
    assert search(db, tax_year=2001) == []
    assert search(db, name="%") == []
