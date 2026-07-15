"""
app/controllers/project_controller.py
---------------------------------------
Controller for the Projects module.

Responsibilities of this file ONLY:
    - Connect ProjectsPage signals to ProjectService calls
    - Compute per-project task counts (via TaskService, read-only)
    - Translate service-layer errors into user-facing status messages

STRICTLY OUT OF SCOPE for this file:
    - Widget construction (belongs to ui/projects_page.py)
    - SQL / persistence details (belongs to app/services/task_service.py)
"""

import logging
from typing import Callable, Optional

from app.models.task import Project
from app.services.task_service import ProjectService, TaskService


logger = logging.getLogger(__name__)


class ProjectController:
    """
    Mediates between ProjectsPage (View) and ProjectService (business logic).

    Args:
        projects_page: the ProjectsPage widget instance.
        project_service: the ProjectService instance.
        task_service: the TaskService instance, used to compute task counts
            and to enforce the "no delete while tasks remain" rule.
        status_callback: optional callable(str) for status-bar messages.
    """

    def __init__(
        self,
        projects_page,
        project_service: ProjectService,
        task_service: TaskService,
        status_callback: Optional[Callable[[str], None]] = None,
    ) -> None:
        self.projects_page = projects_page
        self.project_service = project_service
        self.task_service = task_service
        self.status_callback = status_callback or (lambda msg: None)

        self._connect_signals()
        self.load_projects()

    # ------------------------------------------------------------------
    # Signal wiring
    # ------------------------------------------------------------------
    def _connect_signals(self) -> None:
        self.projects_page.add_project_requested.connect(self.handle_add_project)
        self.projects_page.delete_project_requested.connect(self.handle_delete_project)

    # ------------------------------------------------------------------
    # Data loading
    # ------------------------------------------------------------------
    def load_projects(self) -> None:
        """Fetch all projects with their task counts and refresh the page."""
        try:
            projects = self.project_service.get_all()
            projects_with_counts = [
                (project, len(self.task_service.get_by_project(project.id)))
                for project in projects
            ]
            self.projects_page.populate_projects(projects_with_counts)
        except Exception as exc:
            logger.exception("Failed to load projects")
            self.status_callback(f"Error loading projects: {exc}")

    # ------------------------------------------------------------------
    # Signal handlers
    # ------------------------------------------------------------------
    def handle_add_project(self, fields: dict) -> None:
        """fields: {'name': str, 'description': str}"""
        try:
            project = Project(name=fields["name"], description=fields.get("description", ""))
            self.project_service.create(project)
            self.status_callback(f"Project '{project.name}' added.")
            self.load_projects()
        except ValueError as exc:
            logger.warning("Rejected invalid project input: %s", exc)
            self.status_callback(f"Could not add project: {exc}")
        except Exception as exc:
            logger.exception("Failed to add project")
            self.status_callback(f"Unexpected error adding project: {exc}")

    def handle_delete_project(self, project_id: int) -> None:
        try:
            self.project_service.delete(project_id, self.task_service)
            self.status_callback("Project deleted.")
            self.load_projects()
        except ValueError as exc:
            # Raised by ProjectService.delete() when tasks still reference it.
            logger.info("Blocked project deletion #%s: %s", project_id, exc)
            self.status_callback(str(exc))
        except Exception as exc:
            logger.exception("Failed to delete project #%s", project_id)
            self.status_callback(f"Error deleting project: {exc}")