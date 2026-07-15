# Donezo

A desktop productivity suite built with **Python + PySide6**, using **SQLite** for local storage and a **clean, layered MVC architecture**.

Donezo is designed as a single app with multiple modules under one sidebar. The first module — **Task & Project Manager** — is complete. Additional modules (PDF Tools, Password Vault, Resume Builder, Text Humanizer) are planned but not yet implemented.

---

## Features (current)

- **Dashboard** — live stat cards (total / active / pending / archived tasks)
- **Tasks** — create, update status, and delete tasks with priority and due dates
- **Projects** — group tasks under projects; projects with active tasks can't be deleted
- **Settings** — app info and a "Clear All Data" reset (with confirmation)
- **Expense Reports** *(standalone chart module, not yet linked to real data)* — monthly/yearly bar charts via `matplotlib`

## Tech Stack

| Layer      | Technology        |
|------------|--------------------|
| UI         | PySide6 (Qt for Python) |
| Storage    | SQLite (via Python's `sqlite3`) |
| Charts     | matplotlib |
| Language   | Python 3.12+ |
| Architecture | Clean architecture / MVC |

---

## Project Structure

```
donezo/
├── app/
│   ├── config.py                  # App metadata, paths, logging config
│   ├── controllers/
│   │   ├── task_controller.py
│   │   └── project_controller.py
│   ├── database/
│   │   └── database.py            # Generic SQLite connection + CRUD
│   ├── models/
│   │   └── task.py                # Task, Project dataclasses
│   └── services/
│       └── task_service.py        # TaskService, ProjectService
├── ui/
│   ├── main_window.py             # App shell: sidebar + content stack
│   ├── dashboard.py                # Dashboard page
│   ├── tasks_page.py               # Tasks page
│   ├── projects_page.py            # Projects page
│   ├── settings_page.py            # Settings page
│   └── reports.py                  # Expense chart widgets (matplotlib)
├── data/                           # SQLite database (created at runtime, gitignored)
├── logs/                           # App logs (created at runtime, gitignored)
├── main.py                         # Entry point — wires everything together
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Setup

1. **Clone the repository** and open it in VS Code.

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app**:
   ```bash
   python main.py
   ```

On first run, Donezo creates `data/app.db` (SQLite database) and `logs/app.log` automatically — no manual setup required.

---

## Architecture Notes

Donezo follows a **strict separation of concerns**:

- **Models** (`app/models/`) — plain dataclasses, no I/O.
- **Database** (`app/database/`) — generic, table-agnostic SQLite CRUD wrapper.
- **Services** (`app/services/`) — business logic and rules (e.g. "can't delete a project with tasks"), built on top of the database layer.
- **Views** (`ui/`) — PySide6 widgets only. No database or service imports except for type hints on model classes.
- **Controllers** (`app/controllers/`) — the only layer allowed to import both a Service and a View; connects UI signals to business logic.

This means any layer can be tested or replaced independently — e.g. swapping SQLite for another database would only require changes to `app/database/database.py`.

---

## Screenshots

*(To be added once the UI is finalized. Recommended: Dashboard, Tasks, Projects, and Settings views.)*

---

## Roadmap

- [ ] Automated test suite (`tests/`)
- [ ] PyInstaller build for a standalone Windows `.exe`
- [ ] Link Reports/expense charts to real persisted data
- [ ] Additional suite modules: PDF Tools, Password Vault, Resume Builder, Text Humanizer

---

## License

See [LICENSE](./LICENSE).