"""
ui/projects_page.py
--------------------
Projects page (View layer only). No database or service logic.

A future ProjectController will:
    - listen to this page's signals
    - call ProjectService for persistence
    - push results back via populate_projects()
"""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFrame,
    QScrollArea,
)
from PySide6.QtCore import Signal, Qt


class ProjectCard(QFrame):
    """A single project row: name, description, task count, delete button."""

    delete_clicked = Signal(int)

    def __init__(self, project_id: int, name: str, description: str, task_count: int) -> None:
        super().__init__()
        self.project_id = project_id
        self.setObjectName("projectCard")
        self.setStyleSheet(
            """
            #projectCard {
                background-color: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
            }
            """
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)

        name_label = QLabel(name)
        name_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #111827;")

        desc_label = QLabel(description or "No description")
        desc_label.setStyleSheet("font-size: 12px; color: #6b7280;")

        text_col.addWidget(name_label)
        text_col.addWidget(desc_label)

        count_label = QLabel(f"{task_count} task{'s' if task_count != 1 else ''}")
        count_label.setStyleSheet(
            "font-size: 12px; font-weight: 600; color: #2563eb; "
            "background-color: #eff6ff; border-radius: 10px; padding: 4px 10px;"
        )

        delete_button = QPushButton("Delete")
        delete_button.setCursor(Qt.PointingHandCursor)
        delete_button.setStyleSheet(
            "QPushButton { color: #dc2626; border: none; font-weight: 600; }"
            "QPushButton:hover { text-decoration: underline; }"
        )
        delete_button.clicked.connect(lambda: self.delete_clicked.emit(self.project_id))

        layout.addLayout(text_col, stretch=1)
        layout.addWidget(count_label)
        layout.addWidget(delete_button)


class ProjectsPage(QWidget):
    """
    Displays projects as cards with an add-project form above them.

    Signals:
        add_project_requested(dict): emitted with {'name', 'description'}.
        delete_project_requested(int): project_id to delete.
    """

    add_project_requested = Signal(dict)
    delete_project_requested = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        self.setStyleSheet("background-color: #f9fafb;")
        self._build_ui()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        heading = QLabel("Projects")
        heading.setStyleSheet("font-size: 20px; font-weight: 700; color: #111827;")
        layout.addWidget(heading)

        layout.addWidget(self._build_add_form())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")

        self.list_container = QWidget()
        self.list_layout = QVBoxLayout(self.list_container)
        self.list_layout.setSpacing(10)
        self.list_layout.addStretch(1)

        scroll.setWidget(self.list_container)
        layout.addWidget(scroll, stretch=1)

    def _build_add_form(self) -> QFrame:
        form = QFrame()
        form.setStyleSheet(
            """
            QFrame {
                background-color: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
            }
            QLineEdit {
                border: 1px solid #d1d5db;
                border-radius: 6px;
                padding: 6px 8px;
                font-size: 13px;
            }
            """
        )
        row = QHBoxLayout(form)
        row.setContentsMargins(14, 12, 14, 12)
        row.setSpacing(10)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Project name...")

        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText("Description (optional)...")

        add_button = QPushButton("Add Project")
        add_button.setCursor(Qt.PointingHandCursor)
        add_button.setStyleSheet(
            """
            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 7px 16px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #1d4ed8; }
            """
        )
        add_button.clicked.connect(self._on_add_clicked)

        row.addWidget(self.name_input, stretch=1)
        row.addWidget(self.description_input, stretch=1)
        row.addWidget(add_button)
        return form

    # ------------------------------------------------------------------
    # Internal handlers
    # ------------------------------------------------------------------
    def _on_add_clicked(self) -> None:
        name = self.name_input.text().strip()
        if not name:
            return
        self.add_project_requested.emit(
            {"name": name, "description": self.description_input.text().strip()}
        )
        self.name_input.clear()
        self.description_input.clear()

    # ------------------------------------------------------------------
    # Public API for Controller
    # ------------------------------------------------------------------
    def populate_projects(self, projects_with_counts: list[tuple]) -> None:
        """projects_with_counts: list of (Project, task_count) tuples."""
        while self.list_layout.count() > 1:
            item = self.list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for project, count in projects_with_counts:
            card = ProjectCard(project.id, project.name, project.description, count)
            card.delete_clicked.connect(self.delete_project_requested.emit)
            self.list_layout.insertWidget(self.list_layout.count() - 1, card)