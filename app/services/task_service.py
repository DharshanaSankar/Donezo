"""
app/services/task_service.py
-----------------------------
Business logic layer for the Task & Project Manager module.

Responsibilities of this file ONLY:
    - Own the tasks/projects table schema (create on startup)
    - Provide CRUD operations returning domain model instances
    - Enforce business rules (e.g. can't delete a project with tasks)

STRICTLY OUT OF SCOPE for this file:
    - UI rendering
    - Raw SQL outside of what Database.create_table() needs
"""

import logging
from typing import Optional

from app.database.database import Database
from app.models.task import Project, Task, TaskStatus, TaskPriority


logger = logging.getLogger(__name__)

PROJECTS_TABLE = "projects"
TASKS_TABLE = "tasks"


class ProjectService:
    """Handles persistence and rules for Project entities."""

    def __init__(self, db: Database) -> None:
        self.db = db
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        self.db.create_table(
            PROJECTS_TABLE,
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "name TEXT NOT NULL, "
            "description TEXT, "
            "created_at TEXT NOT NULL",
        )

    def create(self, project: Project) -> Project:
        new_id = self.db.insert(PROJECTS_TABLE, project.to_dict())
        project.id = new_id
        logger.info("Created project #%s: %s", new_id, project.name)
        return project

    def get_all(self) -> list[Project]:
        rows = self.db.fetch_all(PROJECTS_TABLE)
        return [Project.from_row(row) for row in rows]

    def get_by_id(self, project_id: int) -> Optional[Project]:
        row = self.db.fetch_one(PROJECTS_TABLE, "id = ?", (project_id,))
        return Project.from_row(row) if row else None

    def update(self, project: Project) -> None:
        if project.id is None:
            raise ValueError("Cannot update a project without an id.")
        self.db.update(PROJECTS_TABLE, project.to_dict(), "id = ?", (project.id,))

    def delete(self, project_id: int, task_service: "TaskService") -> None:
        """Delete a project, but only if it has no remaining tasks."""
        remaining = task_service.get_by_project(project_id)
        if remaining:
            raise ValueError(
                f"Cannot delete project #{project_id}: it still has {len(remaining)} task(s)."
            )
        self.db.delete(PROJECTS_TABLE, "id = ?", (project_id,))
        logger.info("Deleted project #%s", project_id)

    def delete_all(self) -> None:
        """Delete every project, bypassing the task-count safety check. Used by Settings > Clear All Data."""
        self.db.delete(PROJECTS_TABLE, "1 = 1")
        logger.warning("Deleted ALL projects.")


class TaskService:
    """Handles persistence and rules for Task entities."""

    def __init__(self, db: Database) -> None:
        self.db = db
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        self.db.create_table(
            TASKS_TABLE,
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "project_id INTEGER, "
            "title TEXT NOT NULL, "
            "description TEXT, "
            "due_date TEXT, "
            "priority TEXT NOT NULL DEFAULT 'medium', "
            "status TEXT NOT NULL DEFAULT 'todo', "
            "created_at TEXT NOT NULL, "
            "FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE SET NULL",
        )

    def create(self, task: Task) -> Task:
        new_id = self.db.insert(TASKS_TABLE, task.to_dict())
        task.id = new_id
        logger.info("Created task #%s: %s", new_id, task.title)
        return task

    def get_all(self) -> list[Task]:
        rows = self.db.fetch_all(TASKS_TABLE)
        return [Task.from_row(row) for row in rows]

    def get_by_id(self, task_id: int) -> Optional[Task]:
        row = self.db.fetch_one(TASKS_TABLE, "id = ?", (task_id,))
        return Task.from_row(row) if row else None

    def get_by_project(self, project_id: int) -> list[Task]:
        rows = self.db.fetch_all(TASKS_TABLE, "project_id = ?", (project_id,))
        return [Task.from_row(row) for row in rows]

    def get_by_status(self, status: TaskStatus) -> list[Task]:
        rows = self.db.fetch_all(TASKS_TABLE, "status = ?", (status.value,))
        return [Task.from_row(row) for row in rows]

    def update(self, task: Task) -> None:
        if task.id is None:
            raise ValueError("Cannot update a task without an id.")
        self.db.update(TASKS_TABLE, task.to_dict(), "id = ?", (task.id,))

    def delete(self, task_id: int) -> None:
        self.db.delete(TASKS_TABLE, "id = ?", (task_id,))
        logger.info("Deleted task #%s", task_id)

    def delete_all(self) -> None:
        """Delete every task. Used by Settings > Clear All Data."""
        self.db.delete(TASKS_TABLE, "1 = 1")
        logger.warning("Deleted ALL tasks.")

    def set_status(self, task_id: int, status: TaskStatus) -> None:
        self.db.update(TASKS_TABLE, {"status": status.value}, "id = ?", (task_id,))

    def get_counts(self) -> dict[str, int]:
        """Aggregate counts used by the Dashboard (total/active/pending/archived)."""
        all_tasks = self.get_all()
        return {
            "total": len(all_tasks),
            "active": sum(1 for t in all_tasks if t.status == TaskStatus.IN_PROGRESS),
            "pending": sum(1 for t in all_tasks if t.status == TaskStatus.TODO),
            "archived": sum(1 for t in all_tasks if t.status == TaskStatus.DONE),
        }