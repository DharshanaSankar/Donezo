"""
app/models/task.py
-------------------
Domain models for the Task & Project Manager module.

Responsibilities of this file ONLY:
    - Define the Project and Task data structures
    - Provide simple, self-contained validation/helper methods

STRICTLY OUT OF SCOPE for this file:
    - SQLite / database access (handled by services + database.py)
    - UI rendering
"""

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class Project:
    """Represents a project that groups related tasks."""

    id: Optional[int] = None
    name: str = ""
    description: str = ""
    created_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Project name cannot be empty.")

    @staticmethod
    def from_row(row) -> "Project":
        """Build a Project instance from a sqlite3.Row."""
        return Project(
            id=row["id"],
            name=row["name"],
            description=row["description"] or "",
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    def to_dict(self) -> dict:
        """Serialize for database insert/update (excludes id)."""
        return {
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
        }


@dataclass
class Task:
    """Represents a single task, optionally belonging to a Project."""

    id: Optional[int] = None
    project_id: Optional[int] = None
    title: str = ""
    description: str = ""
    due_date: Optional[date] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    status: TaskStatus = TaskStatus.TODO
    created_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("Task title cannot be empty.")

    @property
    def is_done(self) -> bool:
        return self.status == TaskStatus.DONE

    @property
    def is_overdue(self) -> bool:
        if self.due_date is None or self.is_done:
            return False
        return self.due_date < date.today()

    def mark_done(self) -> None:
        self.status = TaskStatus.DONE

    def mark_in_progress(self) -> None:
        self.status = TaskStatus.IN_PROGRESS

    @staticmethod
    def from_row(row) -> "Task":
        """Build a Task instance from a sqlite3.Row."""
        return Task(
            id=row["id"],
            project_id=row["project_id"],
            title=row["title"],
            description=row["description"] or "",
            due_date=date.fromisoformat(row["due_date"]) if row["due_date"] else None,
            priority=TaskPriority(row["priority"]),
            status=TaskStatus(row["status"]),
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    def to_dict(self) -> dict:
        """Serialize for database insert/update (excludes id)."""
        return {
            "project_id": self.project_id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "priority": self.priority.value,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
        }