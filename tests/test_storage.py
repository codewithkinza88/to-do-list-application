"""
tests/test_storage.py
=====================
Unit tests for :class:`~storage.StorageManager`.

Covers:
* Loading from a non-existent file (returns empty list)
* Loading valid JSON
* Loading corrupted JSON (returns empty list gracefully)
* Loading JSON with an invalid root type
* Saving and round-tripping tasks
* Backup file creation
* Permission error handling
"""

from __future__ import annotations

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from models import Task
from storage import StorageManager


def _make_storage(tmp_dir: str) -> StorageManager:
    """Helper: create a :class:`StorageManager` pointing at a temp directory."""
    return StorageManager(data_dir=tmp_dir)


def _sample_task(task_id: int = 1) -> Task:
    """Return a minimal :class:`Task` for testing."""
    return Task(id=task_id, title=f"Test Task {task_id}")


class TestStorageLoad(unittest.TestCase):
    """Tests for :meth:`StorageManager.load`."""

    def test_load_missing_file_returns_empty(self):
        """Loading from a directory with no tasks.json returns []."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            tasks = storage.load()
            self.assertEqual(tasks, [])

    def test_load_valid_json(self):
        """Loading valid JSON produces the correct Task objects."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            data = [
                {
                    "id": 1,
                    "title": "First Task",
                    "description": "",
                    "priority": "High",
                    "category": "Work",
                    "status": "Pending",
                    "created": "2026-07-01",
                    "due": None,
                    "completed": None,
                }
            ]
            storage.tasks_path.write_text(json.dumps(data), encoding="utf-8")
            tasks = storage.load()
            self.assertEqual(len(tasks), 1)
            self.assertEqual(tasks[0].title, "First Task")
            self.assertEqual(tasks[0].priority, "High")

    def test_load_corrupted_json_returns_empty(self):
        """Corrupted JSON is handled gracefully – returns [] and prints warning."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            storage.tasks_path.write_text("{bad json[[[", encoding="utf-8")
            with patch("builtins.print"):  # suppress output during test
                tasks = storage.load()
            self.assertEqual(tasks, [])

    def test_load_non_list_json_returns_empty(self):
        """JSON with a non-array root type returns [] gracefully."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            storage.tasks_path.write_text('{"key": "value"}', encoding="utf-8")
            with patch("builtins.print"):
                tasks = storage.load()
            self.assertEqual(tasks, [])

    def test_load_skips_invalid_tasks(self):
        """Tasks with missing required fields are skipped; valid ones load."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            data = [
                {"id": 1, "title": "Valid Task"},
                {"no_id_key": True},           # missing 'id'
                {"id": 2},                     # missing 'title'
            ]
            storage.tasks_path.write_text(json.dumps(data), encoding="utf-8")
            with patch("builtins.print"):
                tasks = storage.load()
            self.assertEqual(len(tasks), 1)
            self.assertEqual(tasks[0].title, "Valid Task")

    def test_load_empty_array(self):
        """An empty JSON array file returns an empty list."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            storage.tasks_path.write_text("[]", encoding="utf-8")
            tasks = storage.load()
            self.assertEqual(tasks, [])


class TestStorageSave(unittest.TestCase):
    """Tests for :meth:`StorageManager.save`."""

    def test_save_creates_file(self):
        """Saving tasks creates the JSON file."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            task = _sample_task()
            storage.save([task])
            self.assertTrue(storage.tasks_path.exists())

    def test_save_round_trip(self):
        """Data saved to disk can be loaded back correctly."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            task = _sample_task(42)
            task.description = "Round-trip description"
            task.priority = "High"

            storage.save([task])
            loaded = storage.load()

            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].id, 42)
            self.assertEqual(loaded[0].description, "Round-trip description")
            self.assertEqual(loaded[0].priority, "High")

    def test_save_returns_true_on_success(self):
        """save() returns True on a successful write."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            result = storage.save([_sample_task()])
            self.assertTrue(result)

    def test_save_multiple_tasks(self):
        """Multiple tasks are saved and loaded in order."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            tasks = [_sample_task(i) for i in range(1, 6)]
            storage.save(tasks)
            loaded = storage.load()
            self.assertEqual(len(loaded), 5)
            ids = [t.id for t in loaded]
            self.assertEqual(ids, list(range(1, 6)))

    def test_save_creates_backup(self):
        """A ``.bak`` backup file is created when the data file already exists."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            # First save – creates tasks.json
            storage.save([_sample_task(1)])
            # Second save – should create .bak
            storage.save([_sample_task(2)])
            self.assertTrue(storage.backup_path.exists())

    def test_save_permission_error(self):
        """save() returns False and prints an error on PermissionError."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            with patch.object(
                Path, "write_text", side_effect=PermissionError("denied")
            ):
                with patch("builtins.print"):
                    result = storage.save([_sample_task()])
            self.assertFalse(result)

    def test_save_empty_list(self):
        """Saving an empty list produces a valid ``[]`` JSON file."""
        with tempfile.TemporaryDirectory() as tmp:
            storage = _make_storage(tmp)
            storage.save([])
            content = json.loads(storage.tasks_path.read_text(encoding="utf-8"))
            self.assertEqual(content, [])


class TestStorageDataDir(unittest.TestCase):
    """Tests for directory creation behaviour."""

    def test_data_dir_created_automatically(self):
        """The data directory is created automatically if it does not exist."""
        with tempfile.TemporaryDirectory() as tmp:
            nested = os.path.join(tmp, "nested", "data")
            storage = _make_storage(nested)
            self.assertTrue(os.path.isdir(nested))


if __name__ == "__main__":
    unittest.main(verbosity=2)
