"""
models.py
=========
Data models for TaskFlow CLI.

Defines the :class:`Task` dataclass, which is the core data structure of the
application.  Validation logic is co-located with the model so that invalid
task objects can never be created.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional

from constants import Priority, Status

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Task dataclass
# ---------------------------------------------------------------------------


@dataclass
class Task:
    """Represents a single to-do task.

    Attributes:
        id: Unique integer identifier assigned by :class:`TaskManager`.
        title: Short, mandatory title for the task.
        description: Optional longer description.
        priority: One of ``"High"``, ``"Medium"``, or ``"Low"``.
        category: Free-text category label (e.g. ``"Work"``).
        status: Either ``"Pending"`` or ``"Completed"``.
        created: ISO date string (``YYYY-MM-DD``) when the task was created.
        due: Optional ISO date string for the due date.
        completed: ISO date string when the task was completed, or ``None``.
    """

    id: int
    title: str
    description: str = ""
    priority: str = Priority.MEDIUM
    category: str = "General"
    status: str = Status.PENDING
    created: str = field(default_factory=lambda: date.today().isoformat())
    due: Optional[str] = None
    completed: Optional[str] = None

    # ------------------------------------------------------------------
    # Class methods
    # ------------------------------------------------------------------

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Create a :class:`Task` from a dictionary (e.g. parsed from JSON).

        Args:
            data: A mapping that contains at minimum an ``"id"`` and a
                ``"title"`` key.  Missing optional keys are replaced with
                sensible defaults so that older serialised tasks are
                forwards-compatible.

        Returns:
            A fully initialised :class:`Task` instance.

        Raises:
            ValueError: If ``data`` is missing the ``"id"`` or ``"title"``
                keys, or if those values are of the wrong type.
        """
        if "id" not in data or "title" not in data:
            raise ValueError(
                "Task dictionary must contain 'id' and 'title' keys."
            )
        if not isinstance(data["id"], int):
            raise ValueError("Task 'id' must be an integer.")
        if not isinstance(data["title"], str) or not data["title"].strip():
            raise ValueError("Task 'title' must be a non-empty string.")

        return cls(
            id=data["id"],
            title=data["title"].strip(),
            description=data.get("description", ""),
            priority=data.get("priority", Priority.MEDIUM),
            category=data.get("category", "General"),
            status=data.get("status", Status.PENDING),
            created=data.get("created", date.today().isoformat()),
            due=data.get("due"),
            completed=data.get("completed"),
        )

    # ------------------------------------------------------------------
    # Instance methods
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        """Serialise the task to a plain dictionary suitable for JSON storage.

        Returns:
            A dictionary with all task fields as JSON-serialisable values.
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "category": self.category,
            "status": self.status,
            "created": self.created,
            "due": self.due,
            "completed": self.completed,
        }

    def mark_complete(self) -> None:
        """Mark this task as completed and record the completion date.

        Sets :attr:`status` to ``"Completed"`` and :attr:`completed` to
        today's ISO date string.
        """
        self.status = Status.COMPLETED
        self.completed = date.today().isoformat()
        logger.debug("Task %d marked as completed on %s.", self.id, self.completed)

    def is_overdue(self) -> bool:
        """Check whether the task is overdue.

        A task is overdue when it has a due date that has already passed
        and its status is still ``"Pending"``.

        Returns:
            ``True`` if the task is pending and its due date is in the past,
            ``False`` otherwise.
        """
        if self.due is None or self.status == Status.COMPLETED:
            return False
        try:
            due_date = date.fromisoformat(self.due)
            return due_date < date.today()
        except ValueError:
            logger.warning("Task %d has an invalid due date: %s", self.id, self.due)
            return False

    def is_due_today(self) -> bool:
        """Check whether the task is due today.

        Returns:
            ``True`` if the task's due date equals today's date and it is
            still pending, ``False`` otherwise.
        """
        if self.due is None or self.status == Status.COMPLETED:
            return False
        try:
            return date.fromisoformat(self.due) == date.today()
        except ValueError:
            return False

    def __str__(self) -> str:  # pragma: no cover
        """Return a compact human-readable string representation."""
        due_str = f" | Due: {self.due}" if self.due else ""
        return (
            f"[{self.id}] {self.title} ({self.priority}){due_str} "
            f"[{self.status}]"
        )
