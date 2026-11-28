"""
database.py
Simple SQLite helper functions to store the calculation history.
"""

import sqlite3
from datetime import datetime

DB_NAME = "history.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    """Create the history table if it does not exist yet."""
    with get_connection() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS history (
                   id        INTEGER PRIMARY KEY AUTOINCREMENT,
                   num_vars  INTEGER NOT NULL,
                   equations TEXT NOT NULL,
                   result    TEXT NOT NULL,
                   created   TEXT NOT NULL
               )"""
        )


def save_record(num_vars, equations, result):
    """Insert one solved problem into the database."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO history (num_vars, equations, result, created) VALUES (?, ?, ?, ?)",
            (num_vars, equations, result, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )


def get_all_records():
    """Return all records, newest first."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, num_vars, equations, result, created FROM history ORDER BY id DESC"
        ).fetchall()


def delete_record(record_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM history WHERE id = ?", (record_id,))


def clear_all():
    with get_connection() as conn:
        conn.execute("DELETE FROM history")
