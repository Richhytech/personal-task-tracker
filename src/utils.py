"""
utils.py
Small reusable helper functions: validation and formatting.
"""

from datetime import datetime


def is_valid_date(date_str):
    """Return True if date_str matches YYYY-MM-DD format, False otherwise."""
    if not date_str:
        return True  # due date is optional
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def is_past_date(date_str):
    """Return True if date_str is earlier than today."""
    if not date_str:
        return False
    task_date = datetime.strptime(date_str, "%Y-%m-%d")
    return task_date.date() < datetime.now().date()


def is_valid_priority(priority):
    """Return True if priority is one of Low, Med, High."""
    return priority in ("Low", "Med", "High")


def print_task_row(row):
    """Print a single task row in a readable format. row = (id, desc, due, priority, status)."""
    task_id, description, due_date, priority, status = row
    due = due_date if due_date else "No due date"
    print(f"[{task_id}] {description} | {status} | Due: {due} | Priority: {priority}")
