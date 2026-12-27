"""The SQL for create, read, update and delete, shared by all tables.

Values go in through ? placeholders, which blocks SQL injection. Table and
column names cannot use ?, so they are checked against a fixed list.
"""

COLUMNS = {
    "clients": ("name", "client_type", "email"),
    "tax_categories": ("name",),
    "tax_rates": ("category_id", "tax_year", "lower_paisa", "upper_paisa", "rate_bps"),
    "tax_records": ("client_id", "category_id", "tax_year"),
    "financial_records": ("tax_record_id", "kind", "description", "amount_paisa"),
    "payments": ("tax_record_id", "amount_paisa", "paid_on", "method"),
}


def _check(table, data=()):
    if table not in COLUMNS:
        raise ValueError(f"Unknown table: {table}")
    unknown = set(data) - set(COLUMNS[table])
    if unknown:
        raise ValueError(f"Unknown columns: {unknown}")


def _audit(connection, action, table, row_id):
    connection.execute(
        "INSERT INTO audit_log (action, table_name, row_id) VALUES (?, ?, ?)",
        (action, table, row_id),
    )


def create(connection, table, data):
    _check(table, data)
    names = ", ".join(data)
    marks = ", ".join("?" for _ in data)
    cursor = connection.execute(
        f"INSERT INTO {table} ({names}) VALUES ({marks})", tuple(data.values())
    )
    _audit(connection, "create", table, cursor.lastrowid)
    return cursor.lastrowid


def get(connection, table, row_id):
    _check(table)
    return connection.execute(f"SELECT * FROM {table} WHERE id = ?", (row_id,)).fetchone()


def list_all(connection, table):
    _check(table)
    return connection.execute(f"SELECT * FROM {table} ORDER BY id").fetchall()


def update(connection, table, row_id, data):
    _check(table, data)
    changes = ", ".join(f"{name} = ?" for name in data)
    cursor = connection.execute(
        f"UPDATE {table} SET {changes} WHERE id = ?", (*data.values(), row_id)
    )
    if cursor.rowcount:
        _audit(connection, "update", table, row_id)
    return cursor.rowcount == 1


def delete(connection, table, row_id):
    _check(table)
    cursor = connection.execute(f"DELETE FROM {table} WHERE id = ?", (row_id,))
    if cursor.rowcount:
        _audit(connection, "delete", table, row_id)
    return cursor.rowcount == 1
