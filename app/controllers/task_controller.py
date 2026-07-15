"""
app/controllers/task_controller.py
------------------------------------
Controller for the Task & Project Manager module.

Responsibilities of this file ONLY:
    - Connect TasksPage signals to TaskService calls
    - Push resulting data back into TasksPage / DashboardPage
    - Translate service-layer errors into user-facing status messages

STRICTLY OUT OF SCOPE for this file:
    - Widget construction (belongs to ui/*.py)
    - SQL / persistence details (belongs to app/services/task_service.py)
"""

import logging
from datetime import date
from typing import Callable, Optional

from app.models.task import Task, TaskPriority, TaskStatus
from app.services.task_service import TaskService


logger = logging.getLogger(__name__)


class TaskController:
    """
    Mediates between TasksPage (View) and TaskService (business logic).

    Args:
        tasks_page: the TasksPage widget instance.
        task_service: the TaskService instance (already bound to a Database).
        dashboard_page: optional DashboardPage to keep stat cards in sync.
        status_callback: optional callable(str) for status-bar messages,
            e.g. main_window.show_status_message.
    """

    def __init__(
        self,
        tasks_page,
        task_service: TaskService,
        dashboard_page=None,
        status_callback: Optional[Callable[[str], None]] = None,
    ) -> None:
        self.tasks_page = tasks_page
        self.task_service = task_service
        self.dashboard_page = dashboard_page
        self.status_callback = status_callback or (lambda msg: None)

        self._connect_signals()
        self.load_tasks()

    # ------------------------------------------------------------------
    # Signal wiring
    # ------------------------------------------------------------------
    def _connect_signals(self) -> None:
        self.tasks_page.add_task_requested.connect(self.handle_add_task)
        self.tasks_page.status_change_requested.connect(self.handle_status_change)
        self.tasks_page.delete_requested.connect(self.handle_delete_task)

    # ------------------------------------------------------------------
    # Data loading
    # ------------------------------------------------------------------
    def load_tasks(self) -> None:
        """Fetch all tasks and refresh both the table and dashboard stats."""
        try:
            tasks = self.task_service.get_all()
            self.tasks_page.populate_tasks(tasks)
            self._refresh_dashboard()
        except Exception as exc:
            logger.exception("Failed to load tasks")
            self.status_callback(f"Error loading tasks: {exc}")

    def _refresh_dashboard(self) -> None:
        if self.dashboard_page is None:
            return
        counts = self.task_service.get_counts()
        for key, value in counts.items():
            self.dashboard_page.set_stat(key, str(value))

    # ------------------------------------------------------------------
    # Signal handlers
    # ------------------------------------------------------------------
    def handle_add_task(self, fields: dict) -> None:
        """fields: {'title': str, 'priority': str, 'due_date': 'yyyy-MM-dd'}"""
        try:
            task = Task(
                title=fields["title"],
                priority=TaskPriority(fields["priority"]),
                due_date=date.fromisoformat(fields["due_date"]) if fields.get("due_date") else None,
            )
            self.task_service.create(task)
            self.status_callback(f"Task '{task.title}' added.")
            self.load_tasks()
        except ValueError as exc:
            logger.warning("Rejected invalid task input: %s", exc)
            self.status_callback(f"Could not add task: {exc}")
        except Exception as exc:
            logger.exception("Failed to add task")
            self.status_callback(f"Unexpected error adding task: {exc}")

    def handle_status_change(self, task_id: int, new_status: str) -> None:
        try:
            self.task_service.set_status(task_id, TaskStatus(new_status))
            self.status_callback("Task status updated.")
            self.load_tasks()
        except Exception as exc:
            logger.exception("Failed to update task #%s status", task_id)
            self.status_callback(f"Error updating status: {exc}")

    def handle_delete_task(self, task_id: int) -> None:
        try:
            self.task_service.delete(task_id)
            self.status_callback("Task deleted.")
            self.load_tasks()
        except Exception as exc:
            logger.exception("Failed to delete task #%s", task_id)
            self.status_callback(f"Error deleting task: {exc}")