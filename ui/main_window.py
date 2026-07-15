"""
ui/main_window.py
------------------
Main application window (View layer only).

Responsibilities of this file ONLY:
    - Define the window layout (sidebar + content area + status bar)
    - Expose signals for user actions
    - Provide public methods to update displayed data

STRICTLY OUT OF SCOPE for this file:
    - SQLite / database access
    - Business logic / data processing

A Controller (app/controllers/*.py) will later connect to this
window's signals and call its public update methods.
"""

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QListWidget,
    QStackedWidget,
    QLabel,
    QPushButton,
    QStatusBar,
    QFrame,
)
from PySide6.QtCore import Signal, Qt


class MainWindow(QMainWindow):
    """
    Main application window.

    Signals:
        nav_item_selected(int): emitted when the user picks a sidebar item.
        action_add_clicked(): emitted when the "Add" button is clicked.
        action_refresh_clicked(): emitted when the "Refresh" button is clicked.
    """

    nav_item_selected = Signal(int)
    action_add_clicked = Signal()
    action_refresh_clicked = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("MyDesktopApp")
        self.resize(1000, 650)

        self._build_ui()
        self._connect_signals()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        central_widget = QWidget()
        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(self._build_sidebar())
        root_layout.addWidget(self._build_content_area(), stretch=1)

        self.setCentralWidget(central_widget)
        self.setStatusBar(QStatusBar())

    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setFixedWidth(220)
        sidebar.setObjectName("sidebar")

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 16, 12, 16)
        layout.setSpacing(12)

        title = QLabel("MyDesktopApp")
        title.setStyleSheet("font-size: 16px; font-weight: 600;")
        layout.addWidget(title)

        self.nav_list = QListWidget()
        self.nav_list.addItems(["Dashboard", "Tasks", "Projects", "Settings"])
        layout.addWidget(self.nav_list, stretch=1)

        self.add_button = QPushButton("+ Add")
        self.refresh_button = QPushButton("Refresh")
        layout.addWidget(self.add_button)
        layout.addWidget(self.refresh_button)

        return sidebar

    def _build_content_area(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 20)

        self.content_stack = QStackedWidget()

        # Placeholder pages — real pages will be added as separate
        # widgets in later milestones and pushed into this stack.
        for page_name in ["Dashboard", "Tasks", "Projects", "Settings"]:
            placeholder = QLabel(f"{page_name} content goes here.")
            placeholder.setAlignment(Qt.AlignCenter)
            self.content_stack.addWidget(placeholder)

        layout.addWidget(self.content_stack)
        return container

    # ------------------------------------------------------------------
    # Signal wiring (internal widget events -> public custom signals)
    # ------------------------------------------------------------------
    def _connect_signals(self) -> None:
        self.nav_list.currentRowChanged.connect(self._on_nav_changed)
        self.add_button.clicked.connect(self.action_add_clicked.emit)
        self.refresh_button.clicked.connect(self.action_refresh_clicked.emit)

    def _on_nav_changed(self, index: int) -> None:
        if index >= 0:
            self.content_stack.setCurrentIndex(index)
            self.nav_item_selected.emit(index)

    # ------------------------------------------------------------------
    # Public methods for Controller to update the View
    # ------------------------------------------------------------------
    def show_status_message(self, message: str, timeout_ms: int = 3000) -> None:
        """Display a temporary message in the status bar."""
        self.statusBar().showMessage(message, timeout_ms)

    def set_page(self, index: int) -> None:
        """Programmatically switch the visible content page."""
        self.nav_list.setCurrentRow(index)