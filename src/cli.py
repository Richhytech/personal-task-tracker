"""
cli.py
The menu-driven command-line interface. Calls storage.py and utils.py
to actually do the work.
"""

import storage
import utils


def show_menu():
    """Print the main menu options."""
    print("\n===== PERSONAL TASK TRACKER =====")
    print("1. Add Task")
    print("2. List Tasks")
    print("3. Mark Task Done")
    print("4. Delete Task")
    print("5. Filter Tasks")
    print("6. Sort Tasks")
    print("7. Show Archive")
    print("8. Exit")


def handle_add_task():
    """Prompt the user and add a new task, with validation."""
    description = input("Task description: ").strip()
    if not description:
        print("Error: description cannot be empty. Task not added.")
        return

    due_date = input("Due date (YYYY-MM-DD, optional): ").strip()
    if due_date and not utils.is_valid_date(due_date):
        print("Error: invalid date format. Use YYYY-MM-DD. Task not added.")
        return

    priority = input("Priority (Low/Med/High) [default Med]: ").strip() or "Med"
    if not utils.is_valid_priority(priority):
        print("Error: priority must be Low, Med, or High. Task not added.")
        return

    if due_date and utils.is_past_date(due_date):
        print("Warning: this due date is in the past.")

    new_id = storage.add_task(description, due_date or None, priority)
    print(f"Task added with ID {new_id}.")


def handle_list_tasks():
    """List all active (non-archived) tasks."""
    rows = storage.get_all_tasks()
    if not rows:
        print("No tasks found.")
        return
    for row in rows:
        utils.print_task_row(row)


def handle_mark_done():
    """Mark a task as done by id."""
    try:
        task_id = int(input("Enter task ID to mark done: ").strip())
    except ValueError:
        print("Error: please enter a valid numeric ID.")
        return
    if storage.mark_done(task_id):
        print(f"Task {task_id} marked as Done.")
    else:
        print(f"No task found with ID {task_id}.")


def handle_delete_task():
    """Delete a task by id."""
    try:
        task_id = int(input("Enter task ID to delete: ").strip())
    except ValueError:
        print("Error: please enter a valid numeric ID.")
        return
    if storage.delete_task(task_id):
        print(f"Task {task_id} deleted.")
    else:
        print(f"No task found with ID {task_id}.")


def handle_filter_tasks():
    """Filter tasks by status and/or priority."""
    status = input("Filter by status (Pending/Done, blank to skip): ").strip() or None
    priority = input("Filter by priority (Low/Med/High, blank to skip): ").strip() or None
    rows = storage.filter_tasks(status=status, priority=priority)
    if not rows:
        print("No matching tasks.")
        return
    for row in rows:
        utils.print_task_row(row)

def handle_search_tasks():
    """Search tasks by keyword in description."""
    keyword = input("Enter keyword to search in task descriptions: ").strip()
    if not keyword:
        print("Error: keyword cannot be empty.")
        return
    rows = storage.search_tasks(keyword)
    if not rows:
        print("No matching tasks found.")
        return
    for row in rows:
        utils.print_task_row(row)

def handle_sort_tasks():
    """Sort tasks by due date or priority."""
    by = input("Sort by 'due_date' or 'priority': ").strip()
    if by not in ("due_date", "priority"):
        print("Error: choose 'due_date' or 'priority'.")
        return
    rows = storage.sort_tasks(by=by)
    for row in rows:
        utils.print_task_row(row)


def handle_show_archive():
    """Show archived tasks."""
    rows = storage.get_archived_tasks()
    if not rows:
        print("Archive is empty.")
        return
    for row in rows:
        utils.print_task_row(row)


def run():
    """Main loop for the CLI application."""
    storage.init_db()
    storage.archive_old_tasks()

    actions = {
        "1": handle_add_task,
        "2": handle_list_tasks,
        "3": handle_mark_done,
        "4": handle_delete_task,
        "5": handle_filter_tasks,
        "6": handle_sort_tasks,
        "7": handle_show_archive,
        "8": handle_search_tasks,
    }

    while True:
        show_menu()
        choice = input("Choose an option: ").strip()
        if choice == "9":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid option. Please choose 1-9.")
