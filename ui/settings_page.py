"""
ui/settings_page.py
--------------------
Settings page (View layer only). No database or service logic.

Currently exposes:
    - Read-only app/database info
    - A "Clear All Data" danger action (signal only — a future
      SettingsController decides how to actually wipe data)
"""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
)
from PySide6.QtCore import Signal, Qt


class SettingsPage(QWidget):
    """
    Displays application info and danger-zone actions.

    Signals:
        clear_data_requested(): emitted when the user confirms data reset.
    """

    clear_data_requested = Signal()

    def __init__(self, app_name: str, app_version: str, db_path: str) -> None:
        super().__init__()
        self.setStyleSheet("background-color: #f9fafb;")
        self._app_name = app_name
        self._app_version = app_version
        self._db_path = db_path
        self._build_ui()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        heading = QLabel("Settings")
        heading.setStyleSheet("font-size: 20px; font-weight: 700; color: #111827;")
        layout.addWidget(heading)

        layout.addWidget(self._build_info_card())
        layout.addWidget(self._build_danger_card())
        layout.addStretch(1)

    def _build_info_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet(
            """
            QFrame {
                background-color: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
            }
            """
        )
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        title = QLabel("About")
        title.setStyleSheet("font-size: 14px; font-weight: 700; color: #111827;")
        layout.addWidget(title)

        layout.addLayout(self._info_row("Application", self._app_name))
        layout.addLayout(self._info_row("Version", self._app_version))
        layout.addLayout(self._info_row("Database file", self._db_path))

        return card

    def _info_row(self, label_text: str, value_text: str) -> QHBoxLayout:
        row = QHBoxLayout()
        label = QLabel(label_text)
        label.setStyleSheet("color: #6b7280; font-size: 13px;")
        value = QLabel(value_text)
        value.setStyleSheet("color: #111827; font-size: 13px; font-weight: 600;")
        value.setTextInteractionFlags(Qt.TextSelectableByMouse)
        row.addWidget(label)
        row.addStretch(1)
        row.addWidget(value)
        return row

    def _build_danger_card(self) -> QFrame:
        card = QFrame()
        card.setStyleSheet(
            """
            QFrame {
                background-color: #fef2f2;
                border: 1px solid #fecaca;
                border-radius: 8px;
            }
            """
        )
        layout = QHBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        text_col = QVBoxLayout()
        title = QLabel("Danger Zone")
        title.setStyleSheet("font-size: 14px; font-weight: 700; color: #b91c1c;")
        subtitle = QLabel("Permanently delete all tasks and projects. This cannot be undone.")
        subtitle.setStyleSheet("font-size: 12px; color: #7f1d1d;")
        text_col.addWidget(title)
        text_col.addWidget(subtitle)

        clear_button = QPushButton("Clear All Data")
        clear_button.setCursor(Qt.PointingHandCursor)
        clear_button.setStyleSheet(
            """
            QPushButton {
                background-color: #dc2626;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #b91c1c; }
            """
        )
        clear_button.clicked.connect(self.clear_data_requested.emit)

        layout.addLayout(text_col, stretch=1)
        layout.addWidget(clear_button)
        return card