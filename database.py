"""SQLite storage for the AI Tools Hub.

Tools are seeded from data/tools.json on first run. Favourites and
user-added tools are persisted in SQLite so they survive restarts.
"""
import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "ai_tools.db"
DATA_PATH = Path(__file__).parent / "data" / "tools.json"

SCHEMA = """
CREATE TABLE IF NOT EXISTS tools (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    category TEXT NOT NULL,
    pricing TEXT NOT NULL,
    rating REAL NOT NULL,
    url TEXT NOT NULL,
    description TEXT NOT NULL,
    tags TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS favourites (
    tool_id INTEGER PRIMARY KEY,
    FOREIGN KEY (tool_id) REFERENCES tools (id)
);
"""


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.executescript(SCHEMA)
    count = conn.execute("SELECT COUNT(*) FROM tools").fetchone()[0]
    if count == 0:
        tools = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        conn.executemany(
            "INSERT INTO tools (name, category, pricing, rating, url, description, tags)"
            " VALUES (:name, :category, :pricing, :rating, :url, :description, :tags)",
            tools,
        )
        conn.commit()
    conn.close()


def all_tools():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM tools ORDER BY rating DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_tool(name, category, pricing, rating, url, description, tags):
    conn = get_connection()
    conn.execute(
        "INSERT INTO tools (name, category, pricing, rating, url, description, tags)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        (name, category, pricing, rating, url, description, tags),
    )
    conn.commit()
    conn.close()


def favourite_ids():
    conn = get_connection()
    rows = conn.execute("SELECT tool_id FROM favourites").fetchall()
    conn.close()
    return {r[0] for r in rows}


def toggle_favourite(tool_id):
    conn = get_connection()
    exists = conn.execute(
        "SELECT 1 FROM favourites WHERE tool_id = ?", (tool_id,)
    ).fetchone()
    if exists:
        conn.execute("DELETE FROM favourites WHERE tool_id = ?", (tool_id,))
    else:
        conn.execute("INSERT INTO favourites (tool_id) VALUES (?)", (tool_id,))
    conn.commit()
    conn.close()
