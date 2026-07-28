"""
constants.py
============
Application-wide constants for TaskFlow CLI.

Defines ANSI colours, Unicode symbols, configuration values, and display
strings used throughout the application.  Centralising these values ensures
consistent styling and makes future theming changes trivial.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# ANSI colour codes
# ---------------------------------------------------------------------------


class Color:
    """ANSI escape-code colour palette for terminal output."""

    RESET = "\033[0m"

    # Text colours
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    # Bright variants
    BRIGHT_BLACK = "\033[90m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"

    # Background colours
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_CYAN = "\033[46m"

    # Styles
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"


# ---------------------------------------------------------------------------
# Unicode symbols
# ---------------------------------------------------------------------------


class Symbol:
    """Unicode symbols used in the CLI interface."""

    CHECK = "✔"
    CROSS = "✖"
    WARNING = "⚠"
    ARROW = "→"
    BULLET = "•"
    STAR = "★"
    CLOCK = "🕐"
    CALENDAR = "📅"
    TASK = "📋"
    FIRE = "🔥"
    FOLDER = "📁"
    SEARCH = "🔍"
    CHART = "📊"
    ADD = "➕"
    DELETE = "🗑"
    COMPLETE = "✅"
    PENDING = "⏳"
    HIGH = "🔴"
    MEDIUM = "🟡"
    LOW = "🟢"
    SEPARATOR = "─"
    DOUBLE_SEP = "═"
    DOUBLE_SEP_CHAR = "═"
    CORNER_TL = "╔"
    CORNER_TR = "╗"
    CORNER_BL = "╚"
    CORNER_BR = "╝"
    SIDE = "║"
    T_LEFT = "╠"
    T_RIGHT = "╣"


# ---------------------------------------------------------------------------
# Priority levels
# ---------------------------------------------------------------------------


class Priority:
    """Valid task priority levels."""

    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    ALL: tuple[str, ...] = (HIGH, MEDIUM, LOW)


# ---------------------------------------------------------------------------
# Task status values
# ---------------------------------------------------------------------------


class Status:
    """Valid task status values."""

    PENDING = "Pending"
    COMPLETED = "Completed"
    ALL: tuple[str, ...] = (PENDING, COMPLETED)


# ---------------------------------------------------------------------------
# Application configuration
# ---------------------------------------------------------------------------


class Config:
    """Application configuration constants."""

    APP_NAME = "TaskFlow CLI"
    APP_SUBTITLE = "Professional To-Do Manager"
    APP_VERSION = "1.0.0"
    AUTHOR = "TaskFlow Team"

    # Display
    DISPLAY_WIDTH = 60
    TABLE_WIDTH = 70
    SEPARATOR_CHAR = Symbol.SEPARATOR
    DOUBLE_SEP_CHAR = Symbol.DOUBLE_SEP

    # File paths (relative to project root)
    DATA_DIR = "data"
    TASKS_FILE = "tasks.json"
    BACKUP_SUFFIX = ".bak"

    # Menu items
    MENU_OPTIONS: tuple[str, ...] = (
        f"{Symbol.ADD}  Add Task",
        f"{Symbol.TASK}  View Tasks",
        f"{Symbol.COMPLETE}  Complete Task",
        f"{Symbol.DELETE}  Delete Task",
        f"{Symbol.SEARCH}  Search Tasks",
        f"{Symbol.FOLDER}  Filter Tasks",
        f"{Symbol.CHART}  Statistics",
        "✖  Exit",
    )

    # Default categories
    DEFAULT_CATEGORIES: tuple[str, ...] = (
        "General",
        "Work",
        "Personal",
        "Internship",
        "Study",
        "Health",
        "Finance",
        "Other",
    )


# ---------------------------------------------------------------------------
# Messages
# ---------------------------------------------------------------------------


class Message:
    """User-facing message strings."""

    # Success
    TASK_ADDED = f"{Symbol.CHECK} Task added successfully!"
    TASK_DELETED = f"{Symbol.CHECK} Task deleted successfully!"
    TASK_COMPLETED = f"{Symbol.CHECK} Task marked as completed!"
    SAVED = f"{Symbol.CHECK} Tasks saved."
    LOADED = f"{Symbol.CHECK} Tasks loaded."
    BACKUP_CREATED = f"{Symbol.CHECK} Backup created."

    # Warnings
    NO_TASKS = f"{Symbol.WARNING}  No tasks found."
    NO_RESULTS = f"{Symbol.WARNING}  No matching tasks found."
    ALREADY_COMPLETED = f"{Symbol.WARNING}  Task is already completed."

    # Errors
    INVALID_ID = f"{Symbol.CROSS} Invalid task ID."
    INVALID_CHOICE = f"{Symbol.CROSS} Invalid option. Please try again."
    INVALID_PRIORITY = f"{Symbol.CROSS} Priority must be High, Medium, or Low."
    INVALID_DATE = f"{Symbol.CROSS} Invalid date format. Use YYYY-MM-DD."
    EMPTY_TITLE = f"{Symbol.CROSS} Task title cannot be empty."
    TASK_NOT_FOUND = f"{Symbol.CROSS} Task not found."
    PERMISSION_ERROR = f"{Symbol.CROSS} Permission denied when accessing the data file."
    CORRUPT_JSON = f"{Symbol.CROSS} Data file is corrupted. Starting fresh."
    CONFIRM_DELETE = "Type 'yes' to confirm deletion: "

    # Prompts
    PRESS_ENTER = "\nPress Enter to return to the menu..."
