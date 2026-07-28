"""
storage.py
==========
JSON persistence layer for TaskFlow CLI.

Handles all reading and writing of task data to disk.  The module exposes a
single :class:`StorageManager` class whose public interface is intentionally
narrow: callers load a list of :class:`~models.Task` objects on startup and
save them after any mutation.

Key responsibilities
--------------------
* Auto-create the ``data/`` directory and ``tasks.json`` on first run.
* Gracefully recover from missing or corrupted JSON files.
* Create a ``.bak`` backup before every write so that a failed save never
  destroys existing data.
* Emit structured log messages for every I/O operation.
"""

from __future__ import annotations

import json
import logging
import shutil
from pathlib import Path
from typing import List

from constants import Config, Message
from models import Task

logger = logging.getLogger(__name__)


class StorageManager:
    """Manages persistence of tasks to a JSON file on disk.

    Args:
        data_dir: Path to the directory that will contain ``tasks.json``.
            Defaults to the ``data/`` folder inside the project root.

    Attributes:
        tasks_path: Resolved :class:`pathlib.Path` to ``tasks.json``.
        backup_path: Path used for the rolling backup file.
    """

    def __init__(self, data_dir: str | Path | None = None) -> None:
        if data_dir is None:
            # Locate the project root relative to this source file.
            data_dir = Path(__file__).parent / Config.DATA_DIR
        self._data_dir = Path(data_dir)
        self.tasks_path: Path = self._data_dir / Config.TASKS_FILE
        self.backup_path: Path = self._data_dir / (
            Config.TASKS_FILE + Config.BACKUP_SUFFIX
        )
        self._ensure_data_dir()

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def load(self) -> List[Task]:
        """Load tasks from the JSON file.

        If the file does not exist an empty list is returned (first run).
        If the file contains invalid JSON a warning is emitted and an empty
        list is returned so the application can continue.

        Returns:
            A list of :class:`~models.Task` objects, possibly empty.
        """
        if not self.tasks_path.exists():
            logger.info("Data file not found; starting with empty task list.")
            return []

        try:
            raw = self.tasks_path.read_text(encoding="utf-8")
            data: list[dict] = json.loads(raw)
            if not isinstance(data, list):
                raise ValueError("Root element is not a JSON array.")
            tasks = self._deserialise(data)
            logger.info("Loaded %d task(s) from %s.", len(tasks), self.tasks_path)
            return tasks
        except json.JSONDecodeError as exc:
            logger.error("JSON decode error in %s: %s", self.tasks_path, exc)
            print(f"\n{Message.CORRUPT_JSON}")
            return []
        except (ValueError, KeyError) as exc:
            logger.error("Data integrity error: %s", exc)
            print(f"\n{Message.CORRUPT_JSON}")
            return []
        except PermissionError:
            logger.error("Permission denied reading %s.", self.tasks_path)
            print(f"\n{Message.PERMISSION_ERROR}")
            return []

    def save(self, tasks: List[Task]) -> bool:
        """Persist tasks to the JSON file.

        A backup of the current file (if it exists) is created before writing
        so that a crash mid-write does not destroy data.

        Args:
            tasks: The complete list of :class:`~models.Task` objects to save.

        Returns:
            ``True`` on success, ``False`` if the write failed.
        """
        self._ensure_data_dir()
        self._backup()
        payload = [task.to_dict() for task in tasks]
        try:
            json_str = json.dumps(payload, indent=2, ensure_ascii=False)
            self.tasks_path.write_text(json_str, encoding="utf-8")
            logger.info("Saved %d task(s) to %s.", len(tasks), self.tasks_path)
            return True
        except PermissionError:
            logger.error("Permission denied writing to %s.", self.tasks_path)
            print(f"\n{Message.PERMISSION_ERROR}")
            return False
        except OSError as exc:
            logger.error("I/O error saving tasks: %s", exc)
            return False

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _ensure_data_dir(self) -> None:
        """Create the data directory if it does not already exist."""
        try:
            self._data_dir.mkdir(parents=True, exist_ok=True)
        except PermissionError:
            logger.critical(
                "Cannot create data directory at %s.", self._data_dir
            )

    def _backup(self) -> None:
        """Copy the current tasks file to ``tasks.json.bak``."""
        if self.tasks_path.exists():
            try:
                shutil.copy2(self.tasks_path, self.backup_path)
                logger.debug("Backup written to %s.", self.backup_path)
            except OSError as exc:
                logger.warning("Could not create backup: %s", exc)

    @staticmethod
    def _deserialise(data: list[dict]) -> List[Task]:
        """Convert a list of raw dictionaries to :class:`Task` objects.

        Invalid entries are skipped with a warning so that one bad record
        does not prevent the rest of the file from loading.

        Args:
            data: List of raw task dictionaries from JSON.

        Returns:
            A list of successfully deserialised :class:`Task` objects.
        """
        tasks: List[Task] = []
        for index, item in enumerate(data):
            try:
                tasks.append(Task.from_dict(item))
            except (ValueError, TypeError) as exc:
                logger.warning(
                    "Skipping invalid task at index %d: %s", index, exc
                )
        return tasks
