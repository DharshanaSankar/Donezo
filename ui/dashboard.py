"""
ui/dashboard.py
----------------
Dashboard view (View layer only). No database or business logic.
"""

from PySide6.QtWidgets import (
    QWidget,
    QGridLayout,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QSizePolicy,
)
from PySide6.QtCore import Qt


class StatCard(QFrame):
    """A single statistic card (title + big number + subtitle)."""

    def __init__(self, title: str, value: str, subtitle: str, accent: str) -> None:
        super().__init__()
        self.setObjectName("statCard")
        self.setMinimumHeight(120)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.setStyleSheet(
            f"""
            #statCard {{
                background-color: #ffffff;
                border: 1px solid #e5e7eb;
                border-left: 4px solid {accent};
                border-radius: 8px;
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(6)

        title_label = QLabel(title)
        title_label.setStyleSheet("color: #6b7280; font-size: 12px; font-weight: 600;")

        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(
            "color: #111827; font-size: 28px; font-weight: 700;"
        )

        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("color: #9ca3af; font-size: 11px;")

        layout.addWidget(title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(subtitle_label)

    def set_value(self, value: str) -> None:
        self.value_label.setText(value)


class SectionCard(QFrame):
    """A larger content card used for lists/summaries below the stat row."""

    def __init__(self, title: str) -> None:
        super().__init__()
        self.setObjectName("sectionCard")
        self.setStyleSheet(
            """
            #sectionCard {
                background-color: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
            }
            """
        )

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(18, 16, 18, 16)
        self._layout.setSpacing(10)

        header = QLabel(title)
        header.setStyleSheet("color: #111827; font-size: 14px; font-weight: 700;")
        self._layout.addWidget(header)

        self.body_layout = QVBoxLayout()
        self.body_layout.setSpacing(8)
        self._layout.addLayout(self.body_layout)
        self._layout.addStretch(1)

    def add_row(self, label_text: str, value_text: str) -> None:
        row = QHBoxLayout()
        left = QLabel(label_text)
        left.setStyleSheet("color: #374151; font-size: 13px;")
        right = QLabel(value_text)
        right.setStyleSheet("color: #111827; font-size: 13px; font-weight: 600;")
        row.addWidget(left)
        row.addStretch(1)
        row.addWidget(right)
        self.body_layout.addLayout(row)


class DashboardPage(QWidget):
    """
    Dashboard page: a responsive grid of stat cards plus two summary
    sections. Values are set via set_stat()/populate_summary() by a
    future Controller — this widget holds no data logic itself.
    """

    def __init__(self) -> None:
        super().__init__()
        self.setStyleSheet("background-color: #f9fafb;")

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(24, 24, 24, 24)
        outer_layout.setSpacing(20)

        heading = QLabel("Dashboard")
        heading.setStyleSheet("font-size: 20px; font-weight: 700; color: #111827;")
        outer_layout.addWidget(heading)

        # ---- Stat cards (responsive grid) ----
        self.stats_grid = QGridLayout()
        self.stats_grid.setSpacing(16)

        self._cards: dict[str, StatCard] = {
            "total": StatCard("TOTAL ITEMS", "0", "All records", "#2563eb"),
            "active": StatCard("ACTIVE", "0", "Currently active", "#16a34a"),
            "pending": StatCard("PENDING", "0", "Awaiting action", "#d97706"),
            "archived": StatCard("ARCHIVED", "0", "No longer active", "#6b7280"),
        }
        for i, card in enumerate(self._cards.values()):
            self.stats_grid.addWidget(card, 0, i)
            self.stats_grid.setColumnStretch(i, 1)

        outer_layout.addLayout(self.stats_grid)

        # ---- Summary sections (responsive row) ----
        sections_layout = QHBoxLayout()
        sections_layout.setSpacing(16)

        self.recent_section = SectionCard("Recent Activity")
        self.overview_section = SectionCard("Overview")

        sections_layout.addWidget(self.recent_section, stretch=1)
        sections_layout.addWidget(self.overview_section, stretch=1)

        outer_layout.addLayout(sections_layout, stretch=1)

    # ------------------------------------------------------------------
    # Public API for Controller
    # ------------------------------------------------------------------
    def set_stat(self, key: str, value: str) -> None:
        """Update a stat card's displayed value (key: total/active/pending/archived)."""
        card = self._cards.get(key)
        if card is not None:
            card.set_value(value)

    def resizeEvent(self, event) -> None:
        """Collapse stat grid to 2 columns on narrow widths."""
        columns = 2 if self.width() < 700 else 4
        cards = list(self._cards.values())
        for i in reversed(range(self.stats_grid.count())):
            self.stats_grid.itemAt(i).widget().setParent(None)
        for index, card in enumerate(cards):
            row, col = divmod(index, columns)
            self.stats_grid.addWidget(card, row, col)
        for c in range(columns):
            self.stats_grid.setColumnStretch(c, 1)
        super().resizeEvent(event)