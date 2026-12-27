"""The safe way to add or change data: validate first, then save."""

import sqlite3

from app.errors import ValidationError
from app.repositories import crud
from app.services.validation import clean


def add(connection, table, data):
    try:
        return crud.create(connection, table, clean(table, data))
    except sqlite3.IntegrityError as error:
        raise ValidationError(f"The database rejected this: {error}") from error


def edit(connection, table, row_id, data):
    try:
        return crud.update(connection, table, row_id, clean(table, data))
    except sqlite3.IntegrityError as error:
        raise ValidationError(f"The database rejected this: {error}") from error


def remove(connection, table, row_id):
    try:
        return crud.delete(connection, table, row_id)
    except sqlite3.IntegrityError as error:
        raise ValidationError("This item has linked records and cannot be deleted") from error
