"""
main.py
--------
Application entry point.

Responsibilities of this file ONLY:
    - Configure logging
    - Create the Database connection
    - Instantiate services, pages, and controllers
    - Wire them together and launch the QApplication

NOTE:
    This file replaces the earlier placeholder bootstrap now that
    MainWindow, DashboardPage, TasksPage, TaskService, and
    TaskController all exist.
"""

import sys
import logging

from PySide6.QtWidgets import QApplication, QMessageBox

from app import config
from app.database.database import Database
from app.services.task_service import TaskService, ProjectService
from app.controllers.task_controller import TaskController
from app.controllers.project_controller import ProjectController

from ui.main_window import MainWindow
from ui.dashboard import DashboardPage
from ui.tasks_page import TasksPage
from ui.projects_page import ProjectsPage
from ui.settings_page import SettingsPage


# Indices in MainWindow's content_stack / nav_list, defined in ui/main_window.py
NAV_INDEX_DASHBOARD = 0
NAV_INDEX_TASKS = 1
NAV_INDEX_PROJECTS = 2
NAV_INDEX_SETTINGS = 3


# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
def setup_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL, logging.INFO),
        format=config.LOG_FORMAT,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(config.LOG_FILE_PATH, encoding="utf-8"),
        ],
    )


# ---------------------------------------------------------------------------
# Environment preparation
# ---------------------------------------------------------------------------
def ensure_data_dir() -> None:
    config.ensure_runtime_dirs()


# ---------------------------------------------------------------------------
# Global exception hook
# ---------------------------------------------------------------------------
def install_exception_hook() -> None:
    logger = logging.getLogger("UncaughtException")

    def handle_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        logger.critical(
            "Unhandled exception", exc_info=(exc_type, exc_value, exc_traceback)
        )

    sys.excepthook = handle_exception


# ---------------------------------------------------------------------------
# Wiring: replace placeholder pages in MainWindow's stack with real ones
# ---------------------------------------------------------------------------
def _swap_page(window: MainWindow, index: int, new_widget) -> None:
    """Remove the placeholder widget at `index` and insert the real page."""
    old_widget = window.content_stack.widget(index)
    window.content_stack.removeWidget(old_widget)
    old_widget.deleteLater()
    window.content_stack.insertWidget(index, new_widget)


def build_application(app: QApplication) -> tuple[MainWindow, Database]:
    """Create and wire all layers together. Returns (window, db) for lifecycle mgmt."""
    db = Database(config.DB_PATH)
    db.connect()

    task_service = TaskService(db)
    project_service = ProjectService(db)

    window = MainWindow()
    dashboard_page = DashboardPage()
    tasks_page = TasksPage()
    projects_page = ProjectsPage()
    settings_page = SettingsPage(config.APP_NAME, config.APP_VERSION, str(config.DB_PATH))

    _swap_page(window, NAV_INDEX_DASHBOARD, dashboard_page)
    _swap_page(window, NAV_INDEX_TASKS, tasks_page)
    _swap_page(window, NAV_INDEX_PROJECTS, projects_page)
    _swap_page(window, NAV_INDEX_SETTINGS, settings_page)

    # Controller wires TasksPage <-> TaskService, and refreshes DashboardPage
    task_controller = TaskController(
        tasks_page=tasks_page,
        task_service=task_service,
        dashboard_page=dashboard_page,
        status_callback=window.show_status_message,
    )

    # Controller wires ProjectsPage <-> ProjectService (task counts via TaskService)
    project_controller = ProjectController(
        projects_page=projects_page,
        project_service=project_service,
        task_service=task_service,
        status_callback=window.show_status_message,
    )

    def handle_clear_all_data() -> None:
        reply = QMessageBox.warning(
            window,
            "Clear All Data",
            "This will permanently delete every task and project.\n"
            "This action cannot be undone. Continue?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return
        task_service.delete_all()
        project_service.delete_all()
        task_controller.load_tasks()
        project_controller.load_projects()
        window.show_status_message("All data cleared.")

    settings_page.clear_data_requested.connect(handle_clear_all_data)

    # The sidebar's "+ Add" / "Refresh" buttons act on whichever page is active.
    window.action_refresh_clicked.connect(
        lambda: window.set_page(NAV_INDEX_TASKS)
    )

    return window, db


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main() -> int:
    ensure_data_dir()
    setup_logging()
    install_exception_hook()

    logger = logging.getLogger("Bootstrap")
    logger.info("Starting %s v%s", config.APP_NAME, config.APP_VERSION)

    app = QApplication(sys.argv)
    app.setApplicationName(config.APP_NAME)
    app.setApplicationVersion(config.APP_VERSION)

    window, db = build_application(app)
    window.show()

    exit_code = app.exec()

    db.close()
    logger.info("Application exited with code %s", exit_code)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())