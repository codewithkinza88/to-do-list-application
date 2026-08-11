<div align="center">

# 📋 TaskFlow CLI
### Professional To-Do List Manager

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](./LICENSE)
[![Code Style: PEP8](https://img.shields.io/badge/Code%20Style-PEP%208-green?style=for-the-badge)](https://pep8.org/)
[![Tests](https://img.shields.io/badge/Tests-40%2B%20Unit%20Tests-brightgreen?style=for-the-badge)](./tests/)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-success?style=for-the-badge)]()

**A modern, elegant, and feature-rich command-line task manager built with pure Python.**  
*Designed to demonstrate professional Python fundamentals — ideal for internship portfolios.*

</div>

---

## 📸 Screenshots

> *Run `python todo.py` to see the live, coloured terminal interface.*

| Feature | Description |
|---|---|
| 🎨 **Coloured output** | ANSI colours with Unicode box-drawing borders |
| 📊 **Statistics dashboard** | Visual progress bar and priority breakdown |
| 🔍 **Search & Filter** | Real-time search across all task fields |
| ✅ **Smart completion** | Auto-records completion date on finish |

---

## ✨ Features

### Mandatory (Internship Requirements)

| Feature | Description |
|---|---|
| ➕ **Add Task** | Create tasks with title, description, priority, category, and optional due date |
| 📋 **View Tasks** | Display all tasks in a colour-coded, formatted table |
| ✅ **Complete Task** | Mark tasks as completed — completion date recorded automatically |
| 🗑️ **Delete Task** | Remove tasks with mandatory confirmation prompt |
| 💾 **JSON Persistence** | Tasks are saved automatically to `data/tasks.json` after every operation |

### Bonus Features

| Feature | Description |
|---|---|
| 🔍 **Search** | Search by title, category, priority, or task ID |
| 📁 **Filter** | Filter by status, priority level, or category |
| 📊 **Statistics** | Dashboard with completion rate, priority breakdown, overdue count |
| 🎨 **Coloured CLI** | ANSI colours, Unicode borders, priority icons (🔴🟡🟢) |
| 🛡️ **Backup on Save** | Rolling `.bak` backup before every write |
| ⚠️ **Overdue Detection** | Past-due tasks highlighted in red |
| 📝 **Structured Logging** | All operations logged to `data/taskflow.log` |

---

## 🗂️ Project Structure

```
todo-list-manager/
│
├── todo.py              ← Entry point & interactive menu
├── task_manager.py      ← Business logic (CRUD, search, filter, statistics)
├── storage.py           ← JSON persistence (load, save, backup)
├── models.py            ← Task dataclass with validation
├── utils.py             ← UI helpers, formatters, input prompts
├── constants.py         ← Colours, symbols, config, message strings
│
├── data/
│   └── tasks.json       ← Persistent task storage (auto-created)
│
├── tests/
│   ├── test_task_manager.py  ← 20+ tests for business logic
│   ├── test_storage.py       ← 13+ tests for persistence layer
│   └── test_utils.py         ← 20+ tests for utility functions
│
├── assets/              ← Screenshots for README
│   ├── menu.png
│   ├── add-task.png
│   ├── completed-task.png
│   └── statistics.png
│
├── README.md
├── requirements.txt
├── LICENSE
├── .gitignore
└── CHANGELOG.md
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                    todo.py                          │
│            (Menu · Navigation · UX)                 │
└─────────────────────┬───────────────────────────────┘
                      │ calls
┌─────────────────────▼───────────────────────────────┐
│                task_manager.py                      │
│          (CRUD · Search · Filter · Stats)           │
└──────────┬───────────────────────────────────────────┘
           │ delegates I/O                │ uses models
┌──────────▼──────────┐     ┌────────────▼────────────┐
│     storage.py      │     │        models.py        │
│  (JSON Load/Save/   │     │   (Task dataclass ·     │
│      Backup)        │     │    Validation)          │
└─────────────────────┘     └─────────────────────────┘

   utils.py ───── Shared UI helpers (tables, colours, prompts)
   constants.py ── Colours, symbols, config, message strings
```

---

## 🚀 Getting Started

### Prerequisites

- Python **3.10** or higher
- No third-party packages required — uses the standard library only

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/your-username/taskflow-cli.git
cd taskflow-cli/todo-list-manager

# 2. (Optional) Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 3. Run the application
python todo.py
```

---

## 📖 Usage

```bash
python todo.py
```

The interactive menu provides eight options:

```
╔══════════════════════════════════════════════════════════╗
║  📋  TaskFlow CLI                                        ║
║  Professional To-Do Manager                              ║
║  v1.0.0                                                  ║
╠══════════════════════════════════════════════════════════╣
║  1  ➕  Add Task                                         ║
║  2  📋  View Tasks                                       ║
║  3  ✅  Complete Task                                    ║
║  4  🗑  Delete Task                                      ║
║  5  🔍  Search Tasks                                     ║
║  6  📁  Filter Tasks                                     ║
║  7  📊  Statistics                                       ║
║  8  ✖  Exit                                             ║
╚══════════════════════════════════════════════════════════╝
```

### Adding a Task

```
  →  Task Title: Complete internship project
  →  Description (optional): Build the TaskFlow CLI
  →  Priority (High/Medium/Low): High
  →  Category [General]: Internship
  →  Due Date (YYYY-MM-DD, optional): 2026-07-30

  ✔  Task 'Complete internship project' added with ID 1.
```

---

## 📦 JSON Storage Format

Tasks are stored in `data/tasks.json` as a JSON array:

```json
[
  {
    "id": 1,
    "title": "Complete Internship Task",
    "description": "Finish Task 2 – CLI To-Do Manager",
    "priority": "High",
    "category": "Internship",
    "status": "Pending",
    "created": "2026-07-27",
    "due": "2026-07-30",
    "completed": null
  }
]
```

| Field | Type | Description |
|---|---|---|
| `id` | `int` | Auto-incrementing unique identifier |
| `title` | `str` | Mandatory task title |
| `description` | `str` | Optional longer description |
| `priority` | `str` | `"High"` / `"Medium"` / `"Low"` |
| `category` | `str` | User-defined category label |
| `status` | `str` | `"Pending"` / `"Completed"` |
| `created` | `str` | ISO date (`YYYY-MM-DD`) of creation |
| `due` | `str\|null` | Optional ISO due date |
| `completed` | `str\|null` | ISO date of completion, or `null` |

---

## 🧪 Running Tests

The test suite uses Python's built-in `unittest` framework — no installation required.

```bash
# Run all tests from the project root
python -m unittest discover -s tests -v

# Run a specific test module
python -m unittest tests.test_task_manager -v
python -m unittest tests.test_storage -v
python -m unittest tests.test_utils -v
```

### With Coverage (optional)

```bash
pip install pytest pytest-cov
pytest tests/ --cov=. --cov-report=term-missing
```

**Test coverage breakdown:**

| Module | Tests | Coverage Areas |
|---|---|---|
| `test_task_manager.py` | 20+ | Add, Complete, Delete, Search, Filter, Stats |
| `test_storage.py` | 13+ | Load, Save, Backup, Error Recovery |
| `test_utils.py` | 20+ | Date Validation, Progress Bar, Colorize, Truncate |

---

## 🛠️ Code Quality

This project follows professional Python standards:

| Standard | Implementation |
|---|---|
| **PEP 8** | Consistent formatting, 88-char line limit |
| **PEP 257** | Docstrings on every class, method, and function |
| **Type hints** | Full type annotations throughout (`from __future__ import annotations`) |
| **Dataclasses** | `Task` uses `@dataclass` with field defaults |
| **Pathlib** | All file I/O uses `pathlib.Path` (no raw string paths) |
| **Logging** | `logging` module used instead of `print()` for diagnostics |
| **Constants** | No magic numbers/strings — all values in `constants.py` |
| **Single responsibility** | Each module has one clearly defined purpose |

---

## 🔮 Future Improvements

- [ ] **Edit Task** – update title, description, priority, or due date
- [ ] **Export to CSV / Markdown** – for reporting or sharing
- [ ] **Recurring Tasks** – daily, weekly, or monthly task repetition
- [ ] **Colour themes** – light, dark, or no-colour (`--no-color` flag)
- [ ] **Task notes** – multi-line notes attached to a task
- [ ] **Sorting** – sort table by priority, due date, or creation date

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-new-feature`
3. Commit your changes: `git commit -m "feat: add my new feature"`
4. Push to the branch: `git push origin feature/my-new-feature`
5. Open a Pull Request

Please ensure all tests pass and new code is covered by unit tests.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](./LICENSE) file for details.

---

## 👤 Author

**Kinza Kareem**

- 🐙 GitHub: [@codewithkinza88](https://github.com/codewithkinza88)
- 🔗Linkedin: [Kinza Kareem](https://www.linkedin.com/in/kinzakareem/)


**TaskFlow CLI** was developed as a professional portfolio project demonstrating:
- Clean Python architecture
- Professional CLI design
- Test-driven development
- Open-source documentation standards

---

## 🙏 Acknowledgements

- [Keep a Changelog](https://keepachangelog.com/) – changelog format
- [Semantic Versioning](https://semver.org/) – versioning convention
- [PEP 8](https://peps.python.org/pep-0008/) – Python style guide
- [PEP 257](https://peps.python.org/pep-0257/) – docstring conventions

---

<div align="center">

**⭐ Star this repository if you found it useful!**

Built with dedication and precision

</div>
