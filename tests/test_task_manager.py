"""
tests/test_task_manager.py
==========================
Unit tests for :class:`~task_manager.TaskManager`.

Covers:
* Adding tasks (happy path & validation failures)
* Completing tasks (normal, already-completed, missing)
* Deleting tasks (normal, missing)
* Search (matches and no matches)
* Filtering by status, priority, and category
* Statistics correctness
* ``_next_id`` behaviour on an empty vs. populated list
"""

from __future__ import annotations

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from unittest.mock import MagicMock, patch
from datetime import date

from constants import Priority, Status
from models import Task
from task_manager import TaskManager


class _MockStorage:
    """Minimal in-memory storage stub for unit testing."""

    def __init__(self, initial_tasks=None):
        self._tasks = initial_tasks or []

    def load(self):
        return list(self._tasks)

    def save(self, tasks):
        self._tasks = list(tasks)


class TestTaskManagerAddTask(unittest.TestCase):
    """Tests for :meth:`TaskManager.add_task`."""

    def setUp(self):
        self.manager = TaskManager(storage=_MockStorage())

    def test_add_task_success(self):
        """A valid task is added and returned with status Pending."""
        success, msg, task = self.manager.add_task(
            title="Write unit tests",
            priority=Priority.HIGH,
        )
        self.assertTrue(success)
        self.assertIsNotNone(task)
        self.assertEqual(task.title, "Write unit tests")
        self.assertEqual(task.priority, Priority.HIGH)
        self.assertEqual(task.status, Status.PENDING)
        self.assertEqual(len(self.manager.tasks), 1)

    def test_add_task_assigns_sequential_ids(self):
        """IDs are assigned sequentially starting from 1."""
        _, _, t1 = self.manager.add_task("Task One")
        _, _, t2 = self.manager.add_task("Task Two")
        _, _, t3 = self.manager.add_task("Task Three")
        self.assertEqual([t1.id, t2.id, t3.id], [1, 2, 3])

    def test_add_task_empty_title_fails(self):
        """Empty or whitespace-only titles are rejected."""
        success, msg, task = self.manager.add_task(title="   ")
        self.assertFalse(success)
        self.assertIsNone(task)
        self.assertEqual(len(self.manager.tasks), 0)

    def test_add_task_invalid_priority_fails(self):
        """An unrecognised priority value is rejected."""
        success, msg, task = self.manager.add_task(
            title="Task",
            priority="Critical",
        )
        self.assertFalse(success)
        self.assertIsNone(task)

    def test_add_task_strips_whitespace_from_title(self):
        """Leading/trailing whitespace is stripped from the title."""
        _, _, task = self.manager.add_task(title="  My Task  ")
        self.assertEqual(task.title, "My Task")

    def test_add_task_with_due_date(self):
        """A task with an optional due date is stored correctly."""
        _, _, task = self.manager.add_task(
            title="Deadline Task",
            due="2026-12-31",
        )
        self.assertEqual(task.due, "2026-12-31")

    def test_add_task_default_category(self):
        """Omitting category uses 'General' as the default."""
        _, _, task = self.manager.add_task(title="Uncategorised Task")
        self.assertEqual(task.category, "General")

    def test_add_task_all_priorities(self):
        """All valid priority levels are accepted."""
        for priority in Priority.ALL:
            self.manager.tasks.clear()
            success, _, task = self.manager.add_task(
                title=f"Task {priority}", priority=priority
            )
            self.assertTrue(success, f"Expected success for priority '{priority}'")
            self.assertEqual(task.priority, priority)


class TestTaskManagerCompleteTask(unittest.TestCase):
    """Tests for :meth:`TaskManager.complete_task`."""

    def setUp(self):
        self.manager = TaskManager(storage=_MockStorage())
        self.manager.add_task("Pending Task", priority=Priority.LOW)

    def test_complete_task_success(self):
        """A pending task is marked completed."""
        success, msg = self.manager.complete_task(1)
        self.assertTrue(success)
        task = self.manager.get_task_by_id(1)
        self.assertEqual(task.status, Status.COMPLETED)
        self.assertEqual(task.completed, date.today().isoformat())

    def test_complete_task_already_completed(self):
        """Completing an already-completed task returns failure."""
        self.manager.complete_task(1)
        success, msg = self.manager.complete_task(1)
        self.assertFalse(success)
        self.assertIn("already completed", msg)

    def test_complete_task_not_found(self):
        """Completing a non-existent ID returns failure."""
        success, msg = self.manager.complete_task(999)
        self.assertFalse(success)
        self.assertIn("No task found", msg)


class TestTaskManagerDeleteTask(unittest.TestCase):
    """Tests for :meth:`TaskManager.delete_task`."""

    def setUp(self):
        self.manager = TaskManager(storage=_MockStorage())
        self.manager.add_task("Task to delete")
        self.manager.add_task("Task to keep")

    def test_delete_task_success(self):
        """A task is removed from the in-memory list."""
        success, msg = self.manager.delete_task(1)
        self.assertTrue(success)
        self.assertIsNone(self.manager.get_task_by_id(1))
        self.assertEqual(len(self.manager.tasks), 1)

    def test_delete_task_not_found(self):
        """Deleting a non-existent ID returns failure."""
        success, msg = self.manager.delete_task(999)
        self.assertFalse(success)
        self.assertIn("No task found", msg)
        self.assertEqual(len(self.manager.tasks), 2)

    def test_delete_reduces_count(self):
        """Task count decrements by 1 on successful deletion."""
        before = len(self.manager.tasks)
        self.manager.delete_task(1)
        self.assertEqual(len(self.manager.tasks), before - 1)


class TestTaskManagerSearch(unittest.TestCase):
    """Tests for :meth:`TaskManager.search_tasks`."""

    def setUp(self):
        self.manager = TaskManager(storage=_MockStorage())
        self.manager.add_task("Write report", category="Work", priority=Priority.HIGH)
        self.manager.add_task("Read book",    category="Personal", priority=Priority.LOW)
        self.manager.add_task("Call doctor",  category="Health", priority=Priority.MEDIUM)

    def test_search_by_title_substring(self):
        """Case-insensitive title substring search returns matches."""
        results = self.manager.search_tasks("write")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "Write report")

    def test_search_by_category(self):
        """Search by category name returns the correct task."""
        results = self.manager.search_tasks("health")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "Call doctor")

    def test_search_by_priority(self):
        """Search by priority keyword returns all matching tasks."""
        results = self.manager.search_tasks("high")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].priority, Priority.HIGH)

    def test_search_by_id(self):
        """Search by task ID string returns the correct task."""
        results = self.manager.search_tasks("2")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].id, 2)

    def test_search_no_results(self):
        """A query with no matches returns an empty list."""
        results = self.manager.search_tasks("nonexistent_xyz")
        self.assertEqual(results, [])

    def test_search_empty_query(self):
        """An empty search query returns an empty list."""
        results = self.manager.search_tasks("")
        self.assertEqual(results, [])


class TestTaskManagerFilter(unittest.TestCase):
    """Tests for :meth:`TaskManager.filter_tasks`."""

    def setUp(self):
        self.manager = TaskManager(storage=_MockStorage())
        self.manager.add_task("High pending",    priority=Priority.HIGH,   category="Work")
        self.manager.add_task("Medium pending",  priority=Priority.MEDIUM, category="Personal")
        self.manager.add_task("Low pending",     priority=Priority.LOW,    category="Work")
        # Complete one task
        self.manager.complete_task(1)

    def test_filter_all(self):
        """'all' returns every task."""
        self.assertEqual(len(self.manager.filter_tasks("all")), 3)

    def test_filter_all_returns_copy(self):
        """Modifying the list returned by filter_tasks('all') does not modify the internal tasks list."""
        all_tasks = self.manager.filter_tasks("all")
        initial_len = len(self.manager.tasks)
        all_tasks.pop()
        self.assertEqual(len(self.manager.tasks), initial_len)

    def test_filter_pending(self):
        """'pending' returns only pending tasks."""
        pending = self.manager.filter_tasks("pending")
        self.assertEqual(len(pending), 2)
        for t in pending:
            self.assertEqual(t.status, Status.PENDING)

    def test_filter_completed(self):
        """'completed' returns only completed tasks."""
        completed = self.manager.filter_tasks("completed")
        self.assertEqual(len(completed), 1)
        self.assertEqual(completed[0].status, Status.COMPLETED)

    def test_filter_high_priority(self):
        """'high' returns only high-priority tasks."""
        results = self.manager.filter_tasks("high")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].priority, Priority.HIGH)

    def test_filter_medium_priority(self):
        """'medium' returns only medium-priority tasks."""
        results = self.manager.filter_tasks("medium")
        self.assertEqual(len(results), 1)

    def test_filter_low_priority(self):
        """'low' returns only low-priority tasks."""
        results = self.manager.filter_tasks("low")
        self.assertEqual(len(results), 1)

    def test_filter_by_category(self):
        """Filtering by category name (case-insensitive) returns matches."""
        results = self.manager.filter_tasks("work")
        self.assertEqual(len(results), 2)

    def test_filter_unknown_key_as_category(self):
        """An unrecognised key is treated as a category filter."""
        results = self.manager.filter_tasks("nonexistent_category")
        self.assertEqual(results, [])


class TestTaskManagerStatistics(unittest.TestCase):
    """Tests for :meth:`TaskManager.get_statistics`."""

    def setUp(self):
        self.manager = TaskManager(storage=_MockStorage())

    def test_statistics_empty(self):
        """Statistics on an empty manager return all zeros."""
        stats = self.manager.get_statistics()
        self.assertEqual(stats["total"], 0)
        self.assertEqual(stats["completion_pct"], 0.0)

    def test_statistics_counts(self):
        """Counts reflect the actual state of the task list."""
        self.manager.add_task("T1", priority=Priority.HIGH)
        self.manager.add_task("T2", priority=Priority.MEDIUM)
        self.manager.add_task("T3", priority=Priority.LOW)
        self.manager.complete_task(1)

        stats = self.manager.get_statistics()
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["completed"], 1)
        self.assertEqual(stats["pending"], 2)
        self.assertAlmostEqual(stats["completion_pct"], 33.3, places=1)
        self.assertEqual(stats["high"], 1)
        self.assertEqual(stats["medium"], 1)
        self.assertEqual(stats["low"], 1)

    def test_statistics_overdue(self):
        """Overdue count reflects tasks past their due date."""
        self.manager.add_task("Overdue Task", due="2020-01-01")
        stats = self.manager.get_statistics()
        self.assertEqual(stats["overdue"], 1)


class TestGetCategories(unittest.TestCase):
    """Tests for :meth:`TaskManager.get_categories`."""

    def test_unique_sorted_categories(self):
        """Returns a sorted list of unique category names."""
        manager = TaskManager(storage=_MockStorage())
        manager.add_task("T1", category="Zebra")
        manager.add_task("T2", category="Apple")
        manager.add_task("T3", category="Zebra")  # Duplicate
        cats = manager.get_categories()
        self.assertEqual(cats, ["Apple", "Zebra"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
