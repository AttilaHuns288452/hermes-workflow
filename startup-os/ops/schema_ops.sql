-- Hermes Startup OS Operations, KPI, Financial Ledger & Decision Log Schema

CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    stage TEXT NOT NULL DEFAULT 'DISCOVERY',
    owner_profile TEXT NOT NULL DEFAULT 'default',
    status TEXT NOT NULL DEFAULT 'ACTIVE',
    repo_path TEXT DEFAULT '',
    docs_path TEXT DEFAULT '',
    next_milestone TEXT DEFAULT '',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS kpis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    department TEXT NOT NULL,
    metric_name TEXT NOT NULL,
    target_value REAL,
    actual_value REAL,
    unit TEXT DEFAULT '',
    period TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ledger (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL CHECK (kind IN ('revenue', 'expense')),
    category TEXT NOT NULL,
    amount_php REAL DEFAULT 0,
    amount_usd REAL DEFAULT 0,
    description TEXT NOT NULL,
    occurred_on TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    context TEXT NOT NULL,
    decision TEXT NOT NULL,
    alternatives TEXT DEFAULT '',
    owner TEXT NOT NULL DEFAULT 'default',
    decided_on TEXT NOT NULL
);
