"""
ui/tasks_page.py
-----------------
Tasks page (View layer only). No database or service logic.

A future TaskController will:
    - listen to this page's signals
    - call TaskService for persistence
    - push results back via populate_tasks()
"""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QComboBox,
    QDateEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFrame,
)
from PySide6.QtCore import Signal, QDate, Qt

from app.models.task import TaskPriority, TaskStatus


PRIORITY_COLORS = {
    "low": "#16a34a",
    "medium": "#d97706",
    "high": "#dc2626",
}

STATUS_LABELS = {
    "todo": "To Do",
    "in_progress": "In Progress",
    "done": "Done",
}


class TasksPage(QWidget):
    """
    Displays tasks in a table with an add-task form above it.

    Signals:
        add_task_requested(dict): emitted with new task field values.
        status_change_requested(int, str): (task_id, new_status)
        delete_requested(int): task_id to delete.
    """

    add_task_requested = Signal(dict)
    status_change_requested = Signal(int, str)
    delete_requested = Signal(int)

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

        heading = QLabel("Tasks")
        heading.setStyleSheet("font-size: 20px; font-weight: 700; color: #111827;")
        layout.addWidget(heading)

        layout.addWidget(self._build_add_form())
        layout.addWidget(self._build_table(), stretch=1)

    def _build_add_form(self) -> QFrame:
        form = QFrame()
        form.setObjectName("addForm")
        form.setStyleSheet(
            """
            #addForm {
                background-color: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
            }
            QLineEdit, QComboBox, QDateEdit {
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

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Task title...")

        self.priority_input = QComboBox()
        self.priority_input.addItems([p.value for p in TaskPriority])

        self.due_date_input = QDateEdit()
        self.due_date_input.setDate(QDate.currentDate())
        self.due_date_input.setCalendarPopup(True)

        self.add_button = QPushButton("Add Task")
        self.add_button.setCursor(Qt.PointingHandCursor)
        self.add_button.setStyleSheet(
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
        self.add_button.clicked.connect(self._on_add_clicked)

        row.addWidget(self.title_input, stretch=1)
        row.addWidget(self.priority_input)
        row.addWidget(self.due_date_input)
        row.addWidget(self.add_button)
        return form

    def _build_table(self) -> QTableWidget:
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Title", "Priority", "Due Date", "Status", "Actions"]
        )
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet(
            """
            QTableWidget {
                background-color: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                gridline-color: #f3f4f6;
                font-size: 13px;
            }
            QHeaderView::section {
                background-color: #f3f4f6;
                border: none;
                padding: 8px;
                font-weight: 600;
                color: #374151;
            }
            """
        )
        return self.table

    # ------------------------------------------------------------------
    # Internal handlers
    # ------------------------------------------------------------------
    def _on_add_clicked(self) -> None:
        title = self.title_input.text().strip()
        if not title:
            return
        self.add_task_requested.emit(
            {
                "title": title,
                "priority": self.priority_input.currentText(),
                "due_date": self.due_date_input.date().toString("yyyy-MM-dd"),
            }
        )
        self.title_input.clear()

    # ------------------------------------------------------------------
    # Public API for Controller
    # ------------------------------------------------------------------
    def populate_tasks(self, tasks: list) -> None:
        """tasks: list of Task model instances (or objects with matching attrs)."""
        self.table.setRowCount(0)
        for task in tasks:
            self._add_row(task)

    def _add_row(self, task) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)

        self.table.setItem(row, 0, QTableWidgetItem(task.title))

        priority_item = QTableWidgetItem(task.priority.value.capitalize())
        priority_item.setForeground(Qt.GlobalColor.darkGray)
        self.table.setItem(row, 1, priority_item)

        due = task.due_date.isoformat() if task.due_date else "-"
        self.table.setItem(row, 2, QTableWidgetItem(due))

        status_combo = QComboBox()
        status_combo.addItems([STATUS_LABELS[s.value] for s in TaskStatus])
        status_combo.setCurrentText(STATUS_LABELS[task.status.value])
        status_combo.currentIndexChanged.connect(
            lambda _, t=task: self.status_change_requested.emit(
                t.id, list(TaskStatus)[status_combo.currentIndex()].value
            )
        )
        self.table.setCellWidget(row, 3, status_combo)

        delete_button = QPushButton("Delete")
        delete_button.setCursor(Qt.PointingHandCursor)
        delete_button.setStyleSheet(
            "QPushButton { color: #dc2626; border: none; font-weight: 600; }"
            "QPushButton:hover { text-decoration: underline; }"
        )
        delete_button.clicked.connect(lambda _, t=task: self.delete_requested.emit(t.id))
        self.table.setCellWidget(row, 4, delete_button)