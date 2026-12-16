import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    if "db" not in g:
        db_path = current_app.config["DATABASE"]
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    db.executescript(schema)
    db.commit()
    seed_demo_data(db)


def seed_demo_data(db):
    seeded = db.execute("SELECT value FROM user_preferences WHERE key='demo_seeded'").fetchone()
    if not seeded or seeded["value"] == "1":
        return
    categories = [
        ("University & Academic", "#9b7bff"),
        ("Software Development", "#6e9fff"),
        ("Digital Work", "#53d6c5"),
        ("Computer Management", "#e7b96b"),
        ("File Organization", "#df81cb"),
        ("Daily Responsibilities", "#8d9bac"),
    ]
    for name, color in categories:
        db.execute(
            "INSERT OR IGNORE INTO categories (name, color, is_demo) VALUES (?, ?, 1)",
            (name, color),
        )
    category = db.execute("SELECT id FROM categories WHERE name=?", (categories[0][0],)).fetchone()
    has_tasks = db.execute("SELECT 1 FROM tasks LIMIT 1").fetchone()
    if category and not has_tasks:
        db.execute(
            """INSERT INTO tasks
            (title, description, category_id, frequency, duration_minutes, frustration,
             difficulty, monthly_cost, reliability, is_demo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
            ("Formatting lecture notes", "Demonstration record — edit or remove this sample.", category["id"],
             "Weekly", 45, 3, 2, 0, 3),
        )
    db.execute("UPDATE user_preferences SET value='1' WHERE key='demo_seeded'")
    db.commit()
