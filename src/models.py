"""
models.py
Defines the Task data structure used throughout the app.
"""


class Task:
    """Represents a single task in the tracker."""

    def __init__(self, task_id, description, due_date=None,
                 priority="Med", status="Pending"):
        """
        Create a new Task.

        Args:
            task_id (int): Unique identifier for the task.
            description (str): What the task is about.
            due_date (str): Due date in YYYY-MM-DD format, or None.
            priority (str): One of 'Low', 'Med', 'High'.
            status (str): 'Pending', 'Done', or 'Archived'.
        """
        self.task_id = task_id
        self.description = description
        self.due_date = due_date
        self.priority = priority
        self.status = status

    def __str__(self):
        """Return a readable string representation of the task."""
        due = self.due_date if self.due_date else "No due date"
        return f"[{self.task_id}] {self.description} | {self.status} | {due} | {self.priority}"
