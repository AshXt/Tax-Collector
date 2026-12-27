# Development log

## Milestone 0: planning (approved)
- Layers: Streamlit UI, services, repositories, SQLite.

## Milestone 1: foundation (approved; user confirmed it passed)
- Done: configuration, logging, error handling, entry point, tests.
- Tested on Linux with Python 3.12.3: 5 tests passed.
- Verified by user on Windows.

## Milestone 2: database (approved)
- Done: schema, connection, CRUD, validation, audit log, sample data, demo queries.
- Tested on Linux: 22 tests passed. Windows not yet verified.
- Outstanding: users table has no login yet; audit log does not record who;
  overlapping tax slabs are not checked (Milestone 3).

## Milestone 3: core logic (approved)
- Done: slab calculation, balances, payments, search and filters.
- Tested on Linux: 36 tests passed. Windows not yet verified.
- Outstanding: payment checks apply to record_payment only (the UI must use it);
  no refunds or reversals; no surcharges, credits or exemptions.

## Milestone 4: interface (awaiting approval)
- Done: dashboard, clients, tax records, calculation, payments, reports pages.
- Tested on Linux: 46 tests passed; server answered locally. Not visually checked.
- Outstanding: no login; no screens for rates, categories, or editing entries
  and payments; charts are Milestone 5.
- Restyled interface (dark theme, collection meter, tabs). 46 tests passed; dashboard screenshot checked.
- Added banners with original SVG illustrations, dashboard charts, new fonts. 46 tests passed.
