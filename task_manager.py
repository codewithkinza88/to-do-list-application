"""
task_manager.py
===============
Business logic layer for TaskFlow CLI.

The :class:`TaskManager` class owns the in-memory list of tasks and exposes
methods for every supported CRUD operation plus search, filter, and statistics.
It delegates JSON persistence entirely to :class:`~storage.StorageManager` and
display/formatting to :mod:`utils`.

Design principles
-----------------
* **Single responsibility** – only business logic lives here.
* **Auto-save** – every mutating method calls :meth:`_save` so that data is
  never lost even if the program exits unexpectedly.
* **Defensive** – every public method validates its arguments and returns
  descriptive error information rather than raising exceptions.
"""

from __future__ import annotations

import logging
from datetime import date
from typing import Dict, List, Optional, Tuple

from constants import Config, Priority, Status
from models import Task
from storage import StorageManager

logger = logging.getLogger(__name__)


class TaskManager:
    """Manages the lifecycle of :class:`~models.Task` objects.

    Args:
        storage: A :class:`~storage.StorageManager` instance.  If ``None``,
            a default instance pointing at ``data/tasks.json`` is created.

    Attributes:
        tasks: The current in-memory list of :class:`~models.Task` objects.
    """

    def __init__(self, storage: Optional[StorageManager] = None) -> None:
        self._storage: StorageManager = storage or StorageManager()
        self.tasks: List[Task] = self._storage.load()
        logger.info("TaskManager initialised with %d task(s).", len(self.tasks))

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _next_id(self) -> int:
        """Compute the next available task ID.

        Returns:
            One greater than the current maximum ID, or ``1`` if no tasks exist.
        """
        if not self.tasks:
            return 1
        return max(t.id for t in self.tasks) + 1

    def _find_by_id(self, task_id: int) -> Optional[Task]:
        """Return the task with the given ID, or ``None`` if not found.

        Args:
            task_id: The integer ID to look up.

        Returns:
            A :class:`~models.Task` instance or ``None``.
        """
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def _save(self) -> None:
        """Persist the current task list via the storage layer."""
        self._storage.save(self.tasks)

    # ------------------------------------------------------------------
    # CRUD operations
    # ------------------------------------------------------------------

    def add_task(
        self,
        title: str,
        description: str = "",
        priority: str = Priority.MEDIUM,
        category: str = "General",
        due: Optional[str] = None,
    ) -> Tuple[bool, str, Optional[Task]]:
        """Add a new task.

        Args:
            title: Mandatory non-empty task title.
            description: Optional longer description.
            priority: One of ``"High"``, ``"Medium"``, or ``"Low"``.
            category: Category label.
            due: Optional ``YYYY-MM-DD`` due date string.

        Returns:
            A 3-tuple of ``(success, message, task_or_none)``.
        """
        if not title.strip():
            return False, "Task title cannot be empty.", None
        if priority not in Priority.ALL:
            return False, f"Priority must be one of {Priority.ALL}.", None

        task = Task(
            id=self._next_id(),
            title=title.strip(),
            description=description.strip(),
            priority=priority,
            category=category.strip() or "General",
            due=due or None,
            created=date.today().isoformat(),
        )
        self.tasks.append(task)
        self._save()
        logger.info("Added task %d: '%s'.", task.id, task.title)
        return True, f"Task '{task.title}' added with ID {task.id}.", task

    def get_all_tasks(self) -> List[Task]:
        """Return all tasks sorted by ID.

        Returns:
            Sorted list of all :class:`~models.Task` objects.
        """
        return sorted(self.tasks, key=lambda t: t.id)

    def complete_task(self, task_id: int) -> Tuple[bool, str]:
        """Mark a task as completed.

        Args:
            task_id: The integer ID of the task to complete.

        Returns:
            A 2-tuple of ``(success, message)``.
        """
        task = self._find_by_id(task_id)
        if task is None:
            return False, f"No task found with ID {task_id}."
        if task.status == Status.COMPLETED:
            return False, f"Task {task_id} is already completed."
        task.mark_complete()
        self._save()
        logger.info("Completed task %d.", task_id)
        return True, f"Task '{task.title}' marked as completed."

    def delete_task(self, task_id: int) -> Tuple[bool, str]:
        """Delete a task by ID.

        Args:
            task_id: The integer ID of the task to remove.

        Returns:
            A 2-tuple of ``(success, message)``.
        """
        task = self._find_by_id(task_id)
        if task is None:
            return False, f"No task found with ID {task_id}."
        self.tasks.remove(task)
        self._save()
        logger.info("Deleted task %d: '%s'.", task_id, task.title)
        return True, f"Task '{task.title}' deleted."

    # ------------------------------------------------------------------
    # Search & filter
    # ------------------------------------------------------------------

    def search_tasks(self, query: str) -> List[Task]:
        """Search tasks by title, category, priority, or ID.

        The search is case-insensitive.  A task matches if *query* appears
        anywhere in its title or category, matches its priority exactly
        (case-insensitive), or equals its string ID.

        Args:
            query: The search string entered by the user.

        Returns:
            A list of matching :class:`~models.Task` objects.
        """
        q = query.strip().lower()
        if not q:
            return []
        results: List[Task] = []
        for task in self.tasks:
            if (
                q in task.title.lower()
                or q in task.category.lower()
                or q == task.priority.lower()
                or q == str(task.id)
            ):
                results.append(task)
        return sorted(results, key=lambda t: t.id)

    def filter_tasks(self, filter_key: str) -> List[Task]:
        """Return a filtered subset of tasks.

        Args:
            filter_key: One of:

                * ``"all"`` – all tasks
                * ``"pending"`` – pending tasks only
                * ``"completed"`` – completed tasks only
                * ``"high"`` / ``"medium"`` / ``"low"`` – by priority
                * Any other string is treated as a category name.

        Returns:
            A filtered, ID-sorted list of :class:`~models.Task` objects.
        """
        key = filter_key.strip().lower()
        mapping: Dict[str, List[Task]] = {
            "all": list(self.tasks),
            "pending": [t for t in self.tasks if t.status == Status.PENDING],
            "completed": [t for t in self.tasks if t.status == Status.COMPLETED],
            "high": [t for t in self.tasks if t.priority == Priority.HIGH],
            "medium": [t for t in self.tasks if t.priority == Priority.MEDIUM],
            "low": [t for t in self.tasks if t.priority == Priority.LOW],
        }
        if key in mapping:
            return sorted(mapping[key], key=lambda t: t.id)
        # Treat as category filter
        return sorted(
            [t for t in self.tasks if t.category.lower() == key],
            key=lambda t: t.id,
        )

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    def get_statistics(self) -> Dict[str, int | float]:
        """Compute summary statistics for the current task list.

        Returns:
            A dictionary with the following keys:

            * ``"total"`` – total number of tasks
            * ``"completed"`` – number of completed tasks
            * ``"pending"`` – number of pending tasks
            * ``"completion_pct"`` – percentage completed (0–100, float)
            * ``"high"`` – number of high-priority tasks
            * ``"medium"`` – number of medium-priority tasks
            * ``"low"`` – number of low-priority tasks
            * ``"due_today"`` – tasks due today (pending only)
            * ``"overdue"`` – tasks that are past their due date (pending only)
        """
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t.status == Status.COMPLETED)
        pending = total - completed
        pct = round((completed / total * 100), 1) if total > 0 else 0.0

        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "completion_pct": pct,
            "high": sum(1 for t in self.tasks if t.priority == Priority.HIGH),
            "medium": sum(1 for t in self.tasks if t.priority == Priority.MEDIUM),
            "low": sum(1 for t in self.tasks if t.priority == Priority.LOW),
            "due_today": sum(1 for t in self.tasks if t.is_due_today()),
            "overdue": sum(1 for t in self.tasks if t.is_overdue()),
        }

    # ------------------------------------------------------------------
    # Convenience accessors
    # ------------------------------------------------------------------

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        """Return the task with *task_id*, or ``None``.

        Args:
            task_id: Integer ID.

        Returns:
            A :class:`~models.Task` or ``None``.
        """
        return self._find_by_id(task_id)

    def get_categories(self) -> List[str]:
        """Return a sorted list of all distinct category names in use.

        Returns:
            Sorted list of category strings.
        """
        return sorted({t.category for t in self.tasks})
