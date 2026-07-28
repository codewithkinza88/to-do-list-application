"""
utils.py
========
Utility helpers for TaskFlow CLI.

Contains pure, reusable functions for:
* Terminal rendering (banners, tables, progress bars)
* Formatted input prompts
* Date and ID validation
* Coloured message wrappers
"""

from __future__ import annotations

import logging
import re
from datetime import date
from typing import List, Optional

from constants import Color, Config, Message, Priority, Symbol

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Terminal helpers
# ---------------------------------------------------------------------------


def clear_line() -> None:
    """Print an empty line for visual spacing."""
    print()


def colorize(text: str, *styles: str) -> str:
    """Wrap *text* with one or more ANSI escape codes.

    Args:
        text: The string to colour.
        *styles: One or more :class:`~constants.Color` constants.

    Returns:
        The styled string with a reset code appended.
    """
    prefix = "".join(styles)
    return f"{prefix}{text}{Color.RESET}"


def print_success(message: str) -> None:
    """Print a green success message."""
    print(colorize(f"\n  {Symbol.CHECK}  {message}", Color.BRIGHT_GREEN, Color.BOLD))


def print_error(message: str) -> None:
    """Print a red error message."""
    print(colorize(f"\n  {Symbol.CROSS}  {message}", Color.BRIGHT_RED, Color.BOLD))


def print_warning(message: str) -> None:
    """Print a yellow warning message."""
    print(colorize(f"\n  {Symbol.WARNING}  {message}", Color.BRIGHT_YELLOW, Color.BOLD))


def print_info(message: str) -> None:
    """Print a cyan informational message."""
    print(colorize(f"\n  {Symbol.ARROW}  {message}", Color.BRIGHT_CYAN))


def separator(char: str = Symbol.SEPARATOR, width: int = Config.DISPLAY_WIDTH) -> str:
    """Return a horizontal separator string of the given *width*.

    Args:
        char: The character to repeat.
        width: Total width of the separator line.

    Returns:
        A string of *char* repeated *width* times.
    """
    return char * width


def print_separator(
    char: str = Symbol.SEPARATOR,
    width: int = Config.DISPLAY_WIDTH,
    color: str = Color.BRIGHT_BLACK,
) -> None:
    """Print a coloured horizontal separator line."""
    print(colorize(separator(char, width), color))


# ---------------------------------------------------------------------------
# Banner / header rendering
# ---------------------------------------------------------------------------


def print_banner() -> None:
    """Print the application startup banner with ASCII box drawing."""
    w = Config.DISPLAY_WIDTH
    inner = w - 2

    top = colorize(
        Symbol.CORNER_TL + Symbol.DOUBLE_SEP_CHAR * inner + Symbol.CORNER_TR,
        Color.BRIGHT_CYAN, Color.BOLD,
    )
    mid_sep = colorize(
        Symbol.T_LEFT + Symbol.DOUBLE_SEP_CHAR * inner + Symbol.T_RIGHT,
        Color.BRIGHT_CYAN, Color.BOLD,
    )
    bot = colorize(
        Symbol.CORNER_BL + Symbol.DOUBLE_SEP_CHAR * inner + Symbol.CORNER_BR,
        Color.BRIGHT_CYAN, Color.BOLD,
    )
    side = colorize(Symbol.SIDE, Color.BRIGHT_CYAN, Color.BOLD)

    title_text = f"  {Symbol.TASK}  {Config.APP_NAME}"
    subtitle_text = f"  {Config.APP_SUBTITLE}"
    version_text = f"  v{Config.APP_VERSION}"

    title_line = _padded_banner_line(title_text, inner, Color.BRIGHT_WHITE, Color.BOLD)
    subtitle_line = _padded_banner_line(subtitle_text, inner, Color.BRIGHT_CYAN)
    version_line = _padded_banner_line(version_text, inner, Color.BRIGHT_BLACK)

    clear_line()
    print(top)
    print(f"{side}{title_line}{side}")
    print(f"{side}{subtitle_line}{side}")
    print(f"{side}{version_line}{side}")
    print(mid_sep)


def print_section_header(title: str, icon: str = "") -> None:
    """Print a styled section header.

    Args:
        title: Section title string.
        icon: Optional leading icon character.
    """
    label = f"  {icon}  {title}" if icon else f"  {title}"
    print(colorize(f"\n{label}", Color.BRIGHT_WHITE, Color.BOLD))
    print_separator(color=Color.BRIGHT_CYAN)


def _padded_banner_line(text: str, inner_width: int, *styles: str) -> str:
    """Return a banner line padded to *inner_width* with colour applied.

    Args:
        text: Raw (un-coloured) text.
        inner_width: Target visual width (excluding border characters).
        *styles: Colour constants to apply.

    Returns:
        The coloured, padded string suitable for insertion between box borders.
    """
    padding = inner_width - len(text)
    padded = text + " " * max(padding, 0)
    return colorize(padded, *styles)


# ---------------------------------------------------------------------------
# Menu rendering
# ---------------------------------------------------------------------------


def print_menu(options: tuple[str, ...]) -> None:
    """Print the numbered main menu inside a box.

    Args:
        options: Ordered tuple of option label strings.
    """
    w = Config.DISPLAY_WIDTH
    inner = w - 2
    side = colorize(Symbol.SIDE, Color.BRIGHT_CYAN, Color.BOLD)
    bot = colorize(
        Symbol.CORNER_BL + Symbol.DOUBLE_SEP_CHAR * inner + Symbol.CORNER_BR,
        Color.BRIGHT_CYAN, Color.BOLD,
    )

    for idx, option in enumerate(options, start=1):
        num = colorize(f"  {idx}", Color.BRIGHT_YELLOW, Color.BOLD)
        label = colorize(f"  {option}", Color.WHITE)
        row_text = f"  {idx}  {option}"
        padding = " " * max(inner - len(row_text), 0)
        print(f"{side}{num}{label}{colorize(padding, Color.RESET)}{side}")

    print(bot)
    clear_line()


# ---------------------------------------------------------------------------
# Table rendering
# ---------------------------------------------------------------------------


def print_task_table(tasks: list) -> None:  # 'list' of Task objects
    """Render tasks in a formatted table.

    Args:
        tasks: List of :class:`~models.Task` objects to display.
    """
    if not tasks:
        print_warning("No tasks found.")
        return

    col_widths = {"id": 4, "title": 26, "priority": 8, "status": 10, "due": 12}
    header_fmt = (
        f"{'ID':>{col_widths['id']}}  "
        f"{'TITLE':<{col_widths['title']}}  "
        f"{'PRIORITY':<{col_widths['priority']}}  "
        f"{'STATUS':<{col_widths['status']}}  "
        f"{'DUE':<{col_widths['due']}}"
    )

    clear_line()
    print(colorize(f"  {header_fmt}", Color.BRIGHT_WHITE, Color.BOLD, Color.UNDERLINE))
    print_separator(char=Symbol.SEPARATOR, width=Config.TABLE_WIDTH, color=Color.BRIGHT_BLACK)

    for task in tasks:
        _print_task_row(task, col_widths)

    print_separator(char=Symbol.SEPARATOR, width=Config.TABLE_WIDTH, color=Color.BRIGHT_BLACK)
    print(colorize(f"  Total: {len(tasks)} task(s)", Color.BRIGHT_BLACK))


def _print_task_row(task, col_widths: dict) -> None:  # task: Task
    """Print a single task as a formatted table row.

    Args:
        task: A :class:`~models.Task` instance.
        col_widths: Mapping of column name to character width.
    """
    priority_icon, priority_color = _priority_style(task.priority)
    status_icon, status_color = _status_style(task.status)

    id_str = colorize(f"{task.id:>{col_widths['id']}}", Color.BRIGHT_BLACK)
    title_str = _truncate(task.title, col_widths["title"])

    if task.is_overdue():
        title_str = colorize(f"{title_str:<{col_widths['title']}}", Color.BRIGHT_RED)
    elif task.is_due_today():
        title_str = colorize(f"{title_str:<{col_widths['title']}}", Color.BRIGHT_YELLOW)
    else:
        title_str = colorize(f"{title_str:<{col_widths['title']}}", Color.WHITE)

    priority_str = colorize(
        f"{priority_icon} {task.priority:<{col_widths['priority'] - 2}}",
        priority_color, Color.BOLD,
    )
    status_str = colorize(
        f"{status_icon} {task.status:<{col_widths['status'] - 2}}",
        status_color,
    )
    due_str = colorize(
        f"{(task.due or '—'):<{col_widths['due']}}",
        Color.BRIGHT_BLACK,
    )

    print(f"  {id_str}  {title_str}  {priority_str}  {status_str}  {due_str}")


def _priority_style(priority: str) -> tuple[str, str]:
    """Return the icon and colour for a priority level.

    Args:
        priority: One of ``"High"``, ``"Medium"``, or ``"Low"``.

    Returns:
        A tuple of (icon_string, ansi_colour_string).
    """
    mapping = {
        Priority.HIGH: (Symbol.HIGH, Color.BRIGHT_RED),
        Priority.MEDIUM: (Symbol.MEDIUM, Color.BRIGHT_YELLOW),
        Priority.LOW: (Symbol.LOW, Color.BRIGHT_GREEN),
    }
    return mapping.get(priority, ("?", Color.RESET))


def _status_style(status: str) -> tuple[str, str]:
    """Return the icon and colour for a task status.

    Args:
        status: Either ``"Pending"`` or ``"Completed"``.

    Returns:
        A tuple of (icon_string, ansi_colour_string).
    """
    if status == "Completed":
        return (Symbol.CHECK, Color.BRIGHT_GREEN)
    return (Symbol.PENDING, Color.BRIGHT_YELLOW)


# ---------------------------------------------------------------------------
# Progress bar
# ---------------------------------------------------------------------------


def progress_bar(value: float, total: float, width: int = 30) -> str:
    """Render an ASCII progress bar string.

    Args:
        value: Current value (numerator).
        total: Maximum value (denominator).
        width: Total character width of the bar body.

    Returns:
        A coloured progress bar string, e.g. ``[████████░░░░░░] 50%``.
    """
    if total == 0:
        pct = 0.0
    else:
        pct = min(value / total, 1.0)

    filled = int(pct * width)
    empty = width - filled
    bar_filled = colorize("█" * filled, Color.BRIGHT_CYAN)
    bar_empty = colorize("░" * empty, Color.BRIGHT_BLACK)
    pct_str = colorize(f" {pct * 100:5.1f}%", Color.BRIGHT_WHITE, Color.BOLD)
    return f"[{bar_filled}{bar_empty}]{pct_str}"


# ---------------------------------------------------------------------------
# Input helpers
# ---------------------------------------------------------------------------


def prompt(label: str, default: str = "") -> str:
    """Display a styled prompt and return the user's input.

    Args:
        label: Prompt label shown to the user.
        default: Value returned if the user presses Enter without typing.

    Returns:
        The stripped input string, or *default* if the user provides nothing.
    """
    default_hint = f" [{default}]" if default else ""
    arrow = colorize(Symbol.ARROW, Color.BRIGHT_CYAN, Color.BOLD)
    label_str = colorize(f"{label}{default_hint}: ", Color.BRIGHT_WHITE)
    raw = input(f"  {arrow} {label_str}").strip()
    return raw if raw else default


def prompt_int(label: str, allow_blank: bool = False) -> Optional[int]:
    """Display a styled prompt that expects an integer.

    Args:
        label: Prompt label shown to the user.
        allow_blank: If ``True``, pressing Enter without input returns ``None``.

    Returns:
        The integer entered by the user, or ``None`` if *allow_blank* is
        ``True`` and the user pressed Enter without input.
    """
    while True:
        raw = prompt(label)
        if allow_blank and raw == "":
            return None
        if raw.lstrip("-").isdigit():
            return int(raw)
        print_error(f"'{raw}' is not a valid integer. Please try again.")


def prompt_choice(
    label: str, choices: tuple[str, ...], case_sensitive: bool = False
) -> str:
    """Prompt the user to choose from a fixed set of options.

    Keeps prompting until a valid choice is entered.

    Args:
        label: Prompt label.
        choices: Allowed values.
        case_sensitive: Whether comparison is case-sensitive.

    Returns:
        The valid choice string as entered (title-cased if not case_sensitive).
    """
    options_str = colorize(f"({'/'.join(choices)})", Color.BRIGHT_BLACK)
    while True:
        raw = prompt(f"{label} {options_str}")
        normalised = raw if case_sensitive else raw.title()
        if normalised in choices:
            return normalised
        print_error(f"'{raw}' is not a valid option.")


def press_enter() -> None:
    """Pause execution until the user presses Enter."""
    try:
        input(colorize(Message.PRESS_ENTER, Color.BRIGHT_BLACK))
    except (KeyboardInterrupt, EOFError):
        pass


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------


def validate_date(date_str: str) -> bool:
    """Validate that *date_str* is a well-formed ``YYYY-MM-DD`` date.

    Args:
        date_str: The string to validate.

    Returns:
        ``True`` if valid, ``False`` otherwise.
    """
    pattern = r"^\d{4}-\d{2}-\d{2}$"
    if not re.match(pattern, date_str):
        return False
    try:
        date.fromisoformat(date_str)
        return True
    except ValueError:
        return False


def validate_title(title: str) -> bool:
    """Check that a task title is non-empty after stripping whitespace.

    Args:
        title: The candidate title string.

    Returns:
        ``True`` if valid, ``False`` otherwise.
    """
    return bool(title.strip())


# ---------------------------------------------------------------------------
# String helpers
# ---------------------------------------------------------------------------


def _truncate(text: str, max_len: int, suffix: str = "…") -> str:
    """Truncate *text* to at most *max_len* characters.

    Args:
        text: The source string.
        max_len: Maximum allowed length (including suffix).
        suffix: Character appended when truncation occurs.

    Returns:
        The original string if it fits, or a truncated version ending with
        *suffix*.
    """
    if len(text) <= max_len:
        return text
    return text[: max_len - len(suffix)] + suffix
