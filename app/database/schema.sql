-- Money is whole paisa (Rs 1 = 100). Rates are basis points (100 = 1%).
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE,
  role TEXT NOT NULL CHECK (role IN ('admin','staff')));
CREATE TABLE IF NOT EXISTS clients (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL CHECK (trim(name) <> ''),
  client_type TEXT NOT NULL CHECK (client_type IN ('individual','business')),
  email TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS tax_categories (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS tax_rates (
  id INTEGER PRIMARY KEY,
  category_id INTEGER NOT NULL REFERENCES tax_categories(id),
  tax_year INTEGER NOT NULL,
  lower_paisa INTEGER NOT NULL CHECK (lower_paisa >= 0),
  upper_paisa INTEGER CHECK (upper_paisa > lower_paisa),  -- empty = no upper limit
  rate_bps INTEGER NOT NULL CHECK (rate_bps BETWEEN 0 AND 10000),
  is_demo INTEGER NOT NULL DEFAULT 1 CHECK (is_demo IN (0,1)),
  UNIQUE (category_id, tax_year, lower_paisa));
CREATE TABLE IF NOT EXISTS tax_records (
  id INTEGER PRIMARY KEY,
  client_id INTEGER NOT NULL REFERENCES clients(id),
  category_id INTEGER NOT NULL REFERENCES tax_categories(id),
  tax_year INTEGER NOT NULL CHECK (tax_year BETWEEN 2000 AND 2100),
  UNIQUE (client_id, category_id, tax_year));
CREATE TABLE IF NOT EXISTS financial_records (
  id INTEGER PRIMARY KEY,
  tax_record_id INTEGER NOT NULL REFERENCES tax_records(id),
  kind TEXT NOT NULL CHECK (kind IN ('income','deduction')),
  description TEXT NOT NULL,
  amount_paisa INTEGER NOT NULL CHECK (typeof(amount_paisa)='integer' AND amount_paisa > 0));
CREATE TABLE IF NOT EXISTS tax_calculations (
  id INTEGER PRIMARY KEY,
  tax_record_id INTEGER NOT NULL REFERENCES tax_records(id),
  taxable_paisa INTEGER NOT NULL CHECK (taxable_paisa >= 0),
  tax_due_paisa INTEGER NOT NULL CHECK (tax_due_paisa >= 0),
  rates_used TEXT NOT NULL,
  calculated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS payments (
  id INTEGER PRIMARY KEY,
  tax_record_id INTEGER NOT NULL REFERENCES tax_records(id),
  amount_paisa INTEGER NOT NULL CHECK (typeof(amount_paisa)='integer' AND amount_paisa > 0),
  paid_on TEXT NOT NULL CHECK (date(paid_on, '+0 days') IS paid_on),
  method TEXT NOT NULL CHECK (method IN ('cash','bank','cheque')));
CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id),
  action TEXT NOT NULL, table_name TEXT NOT NULL, row_id INTEGER NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
