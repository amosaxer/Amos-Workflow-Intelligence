PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    color TEXT NOT NULL DEFAULT '#9b7bff',
    is_demo INTEGER NOT NULL DEFAULT 0 CHECK (is_demo IN (0, 1))
);

CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE RESTRICT,
    frequency TEXT NOT NULL CHECK (frequency IN ('Daily', 'Weekly', 'Monthly', 'Occasional')),
    duration_minutes REAL NOT NULL CHECK (duration_minutes >= 0),
    frustration INTEGER NOT NULL CHECK (frustration BETWEEN 1 AND 5),
    difficulty INTEGER NOT NULL CHECK (difficulty BETWEEN 1 AND 5),
    monthly_cost REAL NOT NULL DEFAULT 0 CHECK (monthly_cost >= 0),
    reliability INTEGER NOT NULL DEFAULT 3 CHECK (reliability BETWEEN 1 AND 5),
    maintenance_minutes REAL NOT NULL DEFAULT 0 CHECK (maintenance_minutes >= 0),
    is_demo INTEGER NOT NULL DEFAULT 0 CHECK (is_demo IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS automation_opportunities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL UNIQUE REFERENCES tasks(id) ON DELETE CASCADE,
    recommendation TEXT NOT NULL,
    score REAL NOT NULL,
    rationale TEXT NOT NULL,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS workflows (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    purpose TEXT NOT NULL,
    trigger_text TEXT NOT NULL,
    inputs TEXT NOT NULL,
    steps TEXT NOT NULL,
    tools TEXT NOT NULL,
    outputs TEXT NOT NULL,
    approval TEXT NOT NULL,
    error_handling TEXT NOT NULL,
    difficulty INTEGER NOT NULL CHECK (difficulty BETWEEN 1 AND 5),
    weekly_savings_minutes REAL NOT NULL DEFAULT 0 CHECK (weekly_savings_minutes >= 0),
    source_template TEXT,
    is_demo INTEGER NOT NULL DEFAULT 0 CHECK (is_demo IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS automations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL CHECK (status IN ('Planned', 'Building', 'Testing', 'Active', 'Paused', 'Failed')),
    implementation_date TEXT,
    maintenance_minutes REAL NOT NULL DEFAULT 0 CHECK (maintenance_minutes >= 0),
    errors TEXT NOT NULL DEFAULT '',
    estimated_savings_minutes REAL NOT NULL DEFAULT 0 CHECK (estimated_savings_minutes >= 0),
    actual_savings_minutes REAL NOT NULL DEFAULT 0 CHECK (actual_savings_minutes >= 0),
    is_demo INTEGER NOT NULL DEFAULT 0 CHECK (is_demo IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS time_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER REFERENCES tasks(id) ON DELETE SET NULL,
    log_type TEXT NOT NULL CHECK (log_type IN ('spent', 'saved')),
    minutes REAL NOT NULL CHECK (minutes >= 0),
    logged_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    is_demo INTEGER NOT NULL DEFAULT 0 CHECK (is_demo IN (0, 1))
);

CREATE TABLE IF NOT EXISTS user_preferences (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

INSERT OR IGNORE INTO user_preferences (key, value) VALUES
    ('weight_time', '0.35'),
    ('weight_frustration', '0.20'),
    ('weight_difficulty', '0.15'),
    ('weight_cost', '0.10'),
    ('weight_reliability', '0.10'),
    ('weight_maintenance', '0.10'),
    ('demo_seeded', '0');
