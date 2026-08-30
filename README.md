# Personal Task Tracker

A command-line application for managing daily tasks, with an optional Flask web interface.
Built for the NitHub Python Capstone Project.

## Features
- Add, list, mark done, and delete tasks
- Filter by status or priority; sort by due date or priority
- Data persists in a SQLite database (`data/tasks.db`)
- Warns when adding a task with a past due date
- Automatically archives tasks older than 30 days (still viewable via "Show Archive")
- Optional native Tkinter desktop GUI using the same database

## Requirements
- Python 3.8+
- Tkinter (only needed for the optional GUI). Usually included with Python;
  on Linux you may need to install it separately: `sudo apt-get install python3-tk`

## Setup
1. Clone or download this project.
2. No extra setup needed for the CLI — the database is created automatically on first run.

## Usage

### Command-line version
```bash
cd src
python main.py
```
Follow the numbered menu to add, list, filter, sort, and manage tasks.

### Desktop GUI version (optional)
```bash
cd gui
python gui_app.py
```
A window opens where you can add, complete, delete, and view archived tasks.

## Project Structure
```
personal-task-tracker/
  src/          Core application (models, storage, CLI, utils, entry point)
  gui/          Tkinter desktop interface (gui_app.py)
  data/         SQLite database file
  README.md
```

## Author
RichhyTech (Adams Richard Oluwadarasimi)
