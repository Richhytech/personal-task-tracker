"""
storage.py
Handles all database operations (SQLite) for the Task Tracker.
This is the ONLY file that talks directly to the database.
"""

import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "tasks.db")


def init_db():
    """Create the tasks table if it doesn't already exist (first run)."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            due_date TEXT,
            priority TEXT DEFAULT 'Med',
            status TEXT DEFAULT 'Pending'
        )
    """)
    conn.commit()
    conn.close()


def add_task(description, due_date, priority):
    """Insert a new task into the database. Returns the new task's id."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (description, due_date, priority, status) VALUES (?, ?, ?, 'Pending')",
        (description, due_date, priority)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def get_all_tasks(include_archived=False):
    """Return all tasks. Excludes archived tasks unless include_archived=True."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if include_archived:
        cursor.execute("SELECT id, description, due_date, priority, status FROM tasks")
    else:
        cursor.execute(
            "SELECT id, description, due_date, priority, status FROM tasks WHERE status != 'Archived'"
        )
    rows = cursor.fetchall()
    conn.close()
    return rows


def mark_done(task_id):
    """Mark a task as Done by its id. Returns True if a row was updated."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET status = 'Done' WHERE id = ?", (task_id,))
    updated = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return updated


def delete_task(task_id):
    """Delete a task permanently by its id. Returns True if a row was deleted."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


def filter_tasks(status=None, priority=None):
    """Return tasks filtered by status and/or priority."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    query = "SELECT id, description, due_date, priority, status FROM tasks WHERE status != 'Archived'"
    params = []
    if status:
        query += " AND status = ?"
        params.append(status)
    if priority:
        query += " AND priority = ?"
        params.append(priority)
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows

def search_tasks(keyword):
    """Return tasks where the description contains the keyword (case-insensitive)."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, description, due_date, priority, status FROM tasks "
        "WHERE status != 'Archived' AND description LIKE ?",
        (f"%{keyword}%",)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows

def sort_tasks(by="due_date"):
    """Return tasks sorted by 'due_date' or 'priority'."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    column = "due_date" if by == "due_date" else "priority"
    cursor.execute(
        f"SELECT id, description, due_date, priority, status FROM tasks "
        f"WHERE status != 'Archived' ORDER BY {column}"
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def archive_old_tasks():
    """Move Done tasks older than 30 days into Archived status."""
    cutoff = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tasks SET status = 'Archived' WHERE status = 'Done' AND due_date < ?",
        (cutoff,)
    )
    conn.commit()
    conn.close()


def get_archived_tasks():
    """Return all archived tasks."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, description, due_date, priority, status FROM tasks WHERE status = 'Archived'")
    rows = cursor.fetchall()
    conn.close()
    return rows
