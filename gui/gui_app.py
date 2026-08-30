"""
gui_app.py
A native Tkinter GUI for the Task Tracker.
Reads and writes to the same storage.py / tasks.db as the CLI.
"""

import sys
import os
import tkinter as tk
from abc import ABC, abstractmethod
from tkinter import ttk, messagebox

# Allow importing storage.py and utils.py from the src/ folder
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

import storage
import utils


class Root(ABC):
    """Base lifecycle contract for the task tracker GUI."""

    @abstractmethod
    def initialize(self):
        """Prepare the app state before rendering the UI."""

    @abstractmethod
    def load_data(self):
        """Load task data from storage into the interface."""

    @abstractmethod
    def persist_data(self):
        """Persist current state to storage."""

    @abstractmethod
    def shutdown(self):
        """Clean up and close the window."""


class TaskTrackerGUI(Root):
    """Main window for the Task Tracker Tkinter app."""

    def __init__(self, root):
        """Set up the window, widgets, and load existing tasks."""
        self.root = root
        self.root.title("Personal Task Tracker")
        self.root.geometry("650x450")

        self.initialize()
        self._build_form()
        self._build_search()
        self._build_table()
        self._build_buttons()
        self.load_data()

    def initialize(self):
        """Initialize the database and archive expired tasks."""
        storage.init_db()
        storage.archive_old_tasks()

    def load_data(self):
        """Populate the task list in the table from storage."""
        self.refresh_tasks()

    def persist_data(self):
        """Persist the current task list state to storage.

        The app writes tasks as the user adds, marks done, deletes, or archives them,
        so a no-op here is safe and keeps the contract explicit without duplicating
        storage writes.
        """
        storage.init_db()

    def shutdown(self):
        """Close the Tk window in a clean and predictable way."""
        self.root.destroy()

    def _build_form(self):
        """Create the input fields for adding a new task."""
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill="x")

        ttk.Label(frame, text="Description:").grid(row=0, column=0, sticky="w")
        self.description_entry = ttk.Entry(frame, width=25)
        self.description_entry.grid(row=0, column=1, padx=5)

        ttk.Label(frame, text="Due Date (YYYY-MM-DD):").grid(row=0, column=2, sticky="w")
        self.due_date_entry = ttk.Entry(frame, width=12)
        self.due_date_entry.grid(row=0, column=3, padx=5)

        ttk.Label(frame, text="Priority:").grid(row=0, column=4, sticky="w")
        self.priority_combo = ttk.Combobox(frame, values=["Low", "Med", "High"], width=6, state="readonly")
        self.priority_combo.set("Med")
        self.priority_combo.grid(row=0, column=5, padx=5)

        ttk.Button(frame, text="Add Task", command=self.add_task).grid(row=0, column=6, padx=10)

    def _build_search(self):
        """Create the search input field and search controls."""
        frame = ttk.Frame(self.root, padding=(10, 5, 10, 5))
        frame.pack(fill="x")

        ttk.Label(frame, text="Search:").grid(row=0, column=0, sticky="w")
        self.search_entry = ttk.Entry(frame, width=30)
        self.search_entry.grid(row=0, column=1, padx=5, sticky="ew")
        self.search_entry.bind("<Return>", lambda event: self.search_tasks())

        ttk.Button(frame, text="Search", command=self.search_tasks).grid(row=0, column=2, padx=(0, 5))
        ttk.Button(frame, text="Clear", command=self.clear_search).grid(row=0, column=3)

        frame.columnconfigure(1, weight=1)

    def search_tasks(self):
        """Filter the task table by description or due date text."""
        query = self.search_entry.get().strip().lower()

        for row in self.tree.get_children():
            self.tree.delete(row)

        if not query:
            self.refresh_tasks()
            return

        matches = []
        for task in storage.get_all_tasks():
            row_values = {
                "id": str(task[0]),
                "description": str(task[1] or "").lower(),
                "due_date": str(task[2] or "").lower(),
                "priority": str(task[3] or "").lower(),
                "status": str(task[4] or "").lower(),
            }
            if any(query in value for value in row_values.values()):
                matches.append(task)

        for task in matches:
            self.tree.insert("", "end", values=task)

        if not matches:
            messagebox.showinfo("No results", "No tasks matched your search.")

    def clear_search(self):
        """Clear the search box and restore the full task list."""
        self.search_entry.delete(0, tk.END)
        self.refresh_tasks()

    def _build_table(self):
        """Create the table (Treeview) that lists all tasks."""
        columns = ("id", "description", "due_date", "priority", "status")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=12)
        for col, width in zip(columns, (40, 220, 100, 70, 90)):
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=width)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

    def _build_buttons(self):
        """Create action buttons: mark done, delete, show archive."""
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill="x")

        ttk.Button(frame, text="Mark Done", command=self.mark_done).pack(side="left", padx=5)
        ttk.Button(frame, text="Delete", command=self.delete_task).pack(side="left", padx=5)
        ttk.Button(frame, text="Show Archive", command=self.show_archive).pack(side="left", padx=5)
        ttk.Button(frame, text="Refresh", command=self.refresh_tasks).pack(side="left", padx=5)

    def refresh_tasks(self):
        """Reload the task list from the database into the table."""
        for row in self.tree.get_children():
            self.tree.delete(row)
        for task in storage.get_all_tasks():
            self.tree.insert("", "end", values=task)

        self.persist_data()

    def add_task(self):
        """Validate form input and add a new task."""
        description = self.description_entry.get().strip()
        due_date = self.due_date_entry.get().strip()
        priority = self.priority_combo.get()

        if not description:
            messagebox.showerror("Error", "Description cannot be empty.")
            return
        if due_date and not utils.is_valid_date(due_date):
            messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD.")
            return
        if due_date and utils.is_past_date(due_date):
            messagebox.showwarning("Warning", "This due date is in the past.")

        storage.add_task(description, due_date or None, priority)
        self.description_entry.delete(0, tk.END)
        self.due_date_entry.delete(0, tk.END)
        self.refresh_tasks()

    def _get_selected_id(self):
        """Get the task id of the currently selected row, or None."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select a task", "Please select a task first.")
            return None
        return self.tree.item(selected[0])["values"][0]

    def mark_done(self):
        """Mark the selected task as done."""
        task_id = self._get_selected_id()
        if task_id is not None:
            storage.mark_done(task_id)
            self.refresh_tasks()

    def delete_task(self):
        """Delete the selected task."""
        task_id = self._get_selected_id()
        if task_id is not None:
            storage.delete_task(task_id)
            self.refresh_tasks()

    def show_archive(self):
        """Open a popup window showing archived tasks."""
        archive_win = tk.Toplevel(self.root)
        archive_win.title("Archived Tasks")
        archive_win.geometry("500x300")

        columns = ("id", "description", "due_date", "priority", "status")
        tree = ttk.Treeview(archive_win, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col.replace("_", " ").title())
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        for task in storage.get_archived_tasks():
            tree.insert("", "end", values=task)


if __name__ == "__main__":
    root = tk.Tk()
    app = TaskTrackerGUI(root)
    root.mainloop()
