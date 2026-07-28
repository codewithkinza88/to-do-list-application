"""
todo.py
=======
Entry point and interactive menu for TaskFlow CLI.

This module wires together :class:`~task_manager.TaskManager` and the display
helpers in :mod:`utils` to provide the full interactive experience.  Each menu
option is implemented as a private function, keeping ``main()`` clean and
readable.

Usage::

    python todo.py
"""

from __future__ import annotations

import logging
import os
import sys
from typing import Optional

from constants import Color, Config, Message, Priority, Symbol
from task_manager import TaskManager
from utils import (
    clear_line,
    colorize,
    press_enter,
    print_banner,
    print_error,
    print_info,
    print_menu,
    print_section_header,
    print_separator,
    print_success,
    print_task_table,
    print_warning,
    progress_bar,
    prompt,
    prompt_choice,
    prompt_int,
    validate_date,
    validate_title,
)

# ---------------------------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------------------------

import pathlib as _pathlib
_LOG_FILE = _pathlib.Path(__file__).parent / "data" / "taskflow.log"
_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s – %(message)s",
    handlers=[
        logging.FileHandler(str(_LOG_FILE), encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helper: clear screen
# ---------------------------------------------------------------------------


def _clear_screen() -> None:
    """Clear the terminal screen in a cross-platform manner."""
    os.system("cls" if os.name == "nt" else "clear")


# ---------------------------------------------------------------------------
# Menu handler: Add Task
# ---------------------------------------------------------------------------


def _handle_add_task(manager: TaskManager) -> None:
    """Interactively collect details and add a new task.

    Args:
        manager: The active :class:`~task_manager.TaskManager` instance.
    """
    print_section_header("Add New Task", Symbol.ADD)

    # Title (mandatory)
    while True:
        title = prompt("Task Title")
        if validate_title(title):
            break
        print_error("Task title cannot be empty.")

    # Optional fields
    description = prompt("Description (optional)")
    priority = prompt_choice("Priority", Priority.ALL)
    category = prompt(
        "Category",
        default=Config.DEFAULT_CATEGORIES[0],
    )

    # Due date (optional, validated)
    due: Optional[str] = None
    while True:
        due_raw = prompt("Due Date (YYYY-MM-DD, optional)")
        if not due_raw:
            break
        if validate_date(due_raw):
            due = due_raw
            break
        print_error(Message.INVALID_DATE.lstrip())

    success, message, task = manager.add_task(
        title=title,
        description=description,
        priority=priority,
        category=category,
        due=due,
    )

    if success and task is not None:
        print_success(message)
        clear_line()
        _print_task_detail(task)
    else:
        print_error(message)

    press_enter()


# ---------------------------------------------------------------------------
# Menu handler: View Tasks
# ---------------------------------------------------------------------------


def _handle_view_tasks(manager: TaskManager) -> None:
    """Display all tasks in a formatted table.

    Args:
        manager: The active :class:`~task_manager.TaskManager` instance.
    """
    print_section_header("All Tasks", Symbol.TASK)
    tasks = manager.get_all_tasks()
    print_task_table(tasks)
    press_enter()


# ---------------------------------------------------------------------------
# Menu handler: Complete Task
# ---------------------------------------------------------------------------


def _handle_complete_task(manager: TaskManager) -> None:
    """Mark a task as completed after prompting for its ID.

    Args:
        manager: The active :class:`~task_manager.TaskManager` instance.
    """
    print_section_header("Complete Task", Symbol.COMPLETE)
    pending = manager.filter_tasks("pending")
    if not pending:
        print_warning("There are no pending tasks to complete.")
        press_enter()
        return

    print_task_table(pending)
    task_id = prompt_int("Enter Task ID to mark as complete")
    if task_id is None:
        press_enter()
        return

    success, message = manager.complete_task(task_id)
    if success:
        print_success(message)
    else:
        print_error(message)

    press_enter()


# ---------------------------------------------------------------------------
# Menu handler: Delete Task
# ---------------------------------------------------------------------------


def _handle_delete_task(manager: TaskManager) -> None:
    """Delete a task after confirming the user's intent.

    Args:
        manager: The active :class:`~task_manager.TaskManager` instance.
    """
    print_section_header("Delete Task", Symbol.DELETE)
    tasks = manager.get_all_tasks()
    if not tasks:
        print_warning("No tasks found.")
        press_enter()
        return

    print_task_table(tasks)
    task_id = prompt_int("Enter Task ID to delete")
    if task_id is None:
        press_enter()
        return

    task = manager.get_task_by_id(task_id)
    if task is None:
        print_error("Task not found.")
        press_enter()
        return

    # Confirmation step
    print_warning(f"You are about to delete: [{task.id}] {task.title}")
    confirm = prompt("Type 'yes' to confirm deletion").strip().lower()
    if confirm != "yes":
        print_info("Deletion cancelled.")
        press_enter()
        return

    success, message = manager.delete_task(task_id)
    if success:
        print_success(message)
    else:
        print_error(message)

    press_enter()


# ---------------------------------------------------------------------------
# Menu handler: Search Tasks
# ---------------------------------------------------------------------------


def _handle_search_tasks(manager: TaskManager) -> None:
    """Search tasks by keyword (title, category, priority, or ID).

    Args:
        manager: The active :class:`~task_manager.TaskManager` instance.
    """
    print_section_header("Search Tasks", Symbol.SEARCH)
    query = prompt("Search (title / category / priority / ID)")
    if not query.strip():
        print_warning("Please enter a search term.")
        press_enter()
        return

    results = manager.search_tasks(query)
    if results:
        print_info(f"Found {len(results)} result(s) for '{query}':")
        print_task_table(results)
    else:
        print_warning("No matching tasks found.")

    press_enter()


# ---------------------------------------------------------------------------
# Menu handler: Filter Tasks
# ---------------------------------------------------------------------------


def _handle_filter_tasks(manager: TaskManager) -> None:
    """Display the filter sub-menu and show matching tasks.

    Args:
        manager: The active :class:`~task_manager.TaskManager` instance.
    """
    print_section_header("Filter Tasks", Symbol.FOLDER)

    # Build dynamic filter options (include existing categories)
    static_options = [
        ("1", "All Tasks", "all"),
        ("2", "Pending", "pending"),
        ("3", "Completed", "completed"),
        ("4", "High Priority", "high"),
        ("5", "Medium Priority", "medium"),
        ("6", "Low Priority", "low"),
    ]
    categories = manager.get_categories()
    category_options = [
        (str(i + 7), cat, cat) for i, cat in enumerate(categories)
    ]
    all_options = static_options + category_options

    for num, label, _ in all_options:
        num_str = colorize(f"  {num}", Color.BRIGHT_YELLOW, Color.BOLD)
        label_str = colorize(f"  {label}", Color.WHITE)
        print(f"{num_str}{label_str}")
    clear_line()

    choice = prompt("Filter option")
    key = ""
    for num, _, k in all_options:
        if choice == num:
            key = k
            break

    if not key:
        print_error("Invalid filter option.")
        press_enter()
        return

    results = manager.filter_tasks(key)
    print_task_table(results)
    press_enter()


# ---------------------------------------------------------------------------
# Menu handler: Statistics
# ---------------------------------------------------------------------------


def _handle_statistics(manager: TaskManager) -> None:
    """Display the statistics dashboard.

    Args:
        manager: The active :class:`~task_manager.TaskManager` instance.
    """
    print_section_header("Statistics Dashboard", Symbol.CHART)
    stats = manager.get_statistics()
    w = Config.DISPLAY_WIDTH

    def _stat_row(label: str, value: int | float, color: str = Color.WHITE) -> None:
        label_str = colorize(f"  {label:<24}", Color.BRIGHT_BLACK)
        value_str = colorize(str(value), color, Color.BOLD)
        print(f"{label_str}{value_str}")

    clear_line()
    _stat_row("Total Tasks",        stats["total"],           Color.BRIGHT_WHITE)
    _stat_row("Completed",          stats["completed"],        Color.BRIGHT_GREEN)
    _stat_row("Pending",            stats["pending"],          Color.BRIGHT_YELLOW)
    clear_line()

    # Progress bar
    bar = progress_bar(stats["completed"], stats["total"])
    raw_label = "  Completion Rate"
    label_str = colorize(f"{raw_label:<24}", Color.BRIGHT_BLACK)
    print(f"{label_str} {bar}")
    clear_line()

    print_separator(color=Color.BRIGHT_BLACK)
    _stat_row("🔴 High Priority",   stats["high"],             Color.BRIGHT_RED)
    _stat_row("🟡 Medium Priority", stats["medium"],           Color.BRIGHT_YELLOW)
    _stat_row("🟢 Low Priority",    stats["low"],              Color.BRIGHT_GREEN)
    print_separator(color=Color.BRIGHT_BLACK)

    _stat_row("📅 Due Today",       stats["due_today"],        Color.BRIGHT_CYAN)
    _stat_row("⚠  Overdue",         stats["overdue"],          Color.BRIGHT_RED)
    clear_line()

    press_enter()


# ---------------------------------------------------------------------------
# Detailed task view helper
# ---------------------------------------------------------------------------


def _print_task_detail(task) -> None:  # task: Task
    """Print a detailed view of a single task.

    Args:
        task: A :class:`~models.Task` instance.
    """
    w = Config.DISPLAY_WIDTH
    print_separator(char=Symbol.SEPARATOR, color=Color.BRIGHT_BLACK)

    def _row(label: str, value: str, color: str = Color.WHITE) -> None:
        label_str = colorize(f"  {label + ':':<14}", Color.BRIGHT_BLACK)
        value_str = colorize(value or "—", color)
        print(f"{label_str}{value_str}")

    _row("ID",          str(task.id),          Color.BRIGHT_WHITE)
    _row("Title",       task.title,            Color.BRIGHT_WHITE)
    _row("Description", task.description,      Color.WHITE)
    _row("Priority",    task.priority,         Color.BRIGHT_YELLOW)
    _row("Category",    task.category,         Color.BRIGHT_CYAN)
    _row("Status",      task.status,           Color.BRIGHT_GREEN if task.status == "Completed" else Color.BRIGHT_YELLOW)
    _row("Created",     task.created,          Color.BRIGHT_BLACK)
    _row("Due",         task.due or "—",       Color.BRIGHT_RED if task.is_overdue() else Color.WHITE)
    _row("Completed",   task.completed or "—", Color.BRIGHT_GREEN)

    print_separator(char=Symbol.SEPARATOR, color=Color.BRIGHT_BLACK)


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------


def main() -> None:
    """Application entry point.

    Initialises the :class:`~task_manager.TaskManager`, renders the banner,
    and runs the interactive menu loop until the user exits.
    """
    manager = TaskManager()

    handlers = {
        1: _handle_add_task,
        2: _handle_view_tasks,
        3: _handle_complete_task,
        4: _handle_delete_task,
        5: _handle_search_tasks,
        6: _handle_filter_tasks,
        7: _handle_statistics,
    }

    while True:
        try:
            _clear_screen()
            print_banner()
            print_menu(Config.MENU_OPTIONS)

            raw = prompt("Select option")
            if not raw.isdigit():
                print_error("Invalid option. Please try again.")
                press_enter()
                continue

            choice = int(raw)

            if choice == 8:
                _clear_screen()
                print_banner()
                print_success("Thank you for using TaskFlow CLI. Goodbye!")
                clear_line()
                sys.exit(0)

            handler = handlers.get(choice)
            if handler is None:
                print_error("Invalid option. Please try again.")
                press_enter()
            else:
                _clear_screen()
                print_banner()
                handler(manager)

        except KeyboardInterrupt:
            clear_line()
            print_info("Use option 8 to exit gracefully.")
            press_enter()
        except EOFError:
            # Non-interactive environment or piped input exhausted.
            logger.info("EOFError encountered – exiting.")
            sys.exit(0)


if __name__ == "__main__":
    main()
