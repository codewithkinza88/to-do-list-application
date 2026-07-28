# Changelog

All notable changes to **TaskFlow CLI** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] – 2026-07-27

### Added

#### Core Features
- **Add Task** – interactively create tasks with title, description, priority,
  category, and optional due date.
- **View Tasks** – display all tasks in a colour-coded, formatted table
  with overdue highlighting.
- **Complete Task** – mark any pending task as completed; records completion date.
- **Delete Task** – remove a task permanently with a mandatory confirmation step.
- **Persistent JSON Storage** – tasks are automatically saved to `data/tasks.json`
  after every mutating operation.

#### Bonus Features
- **Search** – case-insensitive search across task title, category, priority, and ID.
- **Filter** – filter tasks by status (pending/completed), priority level, or category.
- **Statistics Dashboard** – real-time summary: total, completed, pending,
  completion percentage (with progress bar), priority breakdown, due-today count,
  and overdue count.
- **Priority System** – three levels: High 🔴, Medium 🟡, Low 🟢.
- **Category Support** – free-text category labels with built-in defaults.
- **Due Dates** – optional `YYYY-MM-DD` due dates with overdue detection.
- **Colourful CLI** – ANSI colour output with Unicode box-drawing borders.
- **Input Validation** – every user input is validated; the app never crashes on
  bad input.
- **Backup on Save** – a `tasks.json.bak` backup is created before every write.
- **Graceful Error Handling** – handles `KeyboardInterrupt`, `EOFError`,
  corrupted JSON, missing files, and permission errors.
- **Structured Logging** – all I/O and business-logic events are logged to
  `data/taskflow.log`.

#### Developer Experience
- Clean six-module architecture: `todo.py`, `task_manager.py`, `storage.py`,
  `models.py`, `utils.py`, `constants.py`.
- Full type hints on every function and method.
- PEP 257 docstrings on every class and function.
- 40+ unit tests across three test modules (`test_task_manager.py`,
  `test_storage.py`, `test_utils.py`).
- MIT License.
- Professional `README.md` with badges, architecture diagram, and usage guide.
- `.gitignore` covering Python, virtual environments, IDEs, and OS artefacts.

---

## [Unreleased]

### Planned
- Export tasks to CSV / Markdown.
- Recurring tasks with interval support.
- Task editing (update title, description, priority, due date).
- Colour theme selection (light / dark / no-colour).
- `--no-color` CLI flag for piped / CI environments.
