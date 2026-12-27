"""Opens the database safely and creates the tables."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


@contextmanager
def connect(path):
    """Save all changes if the block succeeds, undo all of them if it fails."""
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row  # read columns by name
    connection.execute("PRAGMA foreign_keys = ON")  # SQLite has this off by default
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialise_database(path):
    with connect(path) as connection:
        connection.executescript(SCHEMA.read_text(encoding="utf-8"))
