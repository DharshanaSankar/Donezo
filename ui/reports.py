"""
ui/reports.py
-------------
Expense chart widgets (View layer only). No database access.

Responsibilities of this file ONLY:
    - Render a Monthly expense bar chart
    - Render a Yearly expense bar chart
    - Expose refresh(data) methods so a Controller can push new data

Expected input data format (provided by Controller):
    monthly_data: list[tuple[str, float]]
        e.g. [("Jan", 1200.0), ("Feb", 950.5), ...]
    yearly_data: list[tuple[str, float]]
        e.g. [("2023", 14500.0), ("2024", 16800.0), ...]
"""

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout
from PySide6.QtCore import Qt


class _BaseChart(FigureCanvasQTAgg):
    """Shared matplotlib canvas configuration for expense charts."""

    def __init__(self, title: str) -> None:
        self.figure = Figure(figsize=(6, 3.5), dpi=100)
        super().__init__(self.figure)

        self.axes = self.figure.add_subplot(111)
        self._title = title
        self._style_axes()

    def _style_axes(self) -> None:
        self.axes.set_title(self._title, fontsize=11, fontweight="bold", color="#111827")
        self.axes.spines["top"].set_visible(False)
        self.axes.spines["right"].set_visible(False)
        self.axes.tick_params(colors="#374151", labelsize=8)
        self.figure.tight_layout()

    def render(self, labels: list[str], values: list[float], color: str) -> None:
        self.axes.clear()
        self._style_axes()

        bars = self.axes.bar(labels, values, color=color, width=0.55)
        self.axes.set_ylabel("Amount", fontsize=9, color="#374151")

        for bar, value in zip(bars, values):
            self.axes.annotate(
                f"{value:,.0f}",
                xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                fontsize=7,
                color="#111827",
            )

        self.figure.tight_layout()
        self.draw()


class MonthlyExpenseChart(_BaseChart):
    """Bar chart showing expenses grouped by month."""

    def __init__(self) -> None:
        super().__init__("Monthly Expenses")

    def refresh(self, monthly_data: list[tuple[str, float]]) -> None:
        if not monthly_data:
            labels, values = [], []
        else:
            labels, values = zip(*monthly_data)
            labels, values = list(labels), list(values)
        self.render(labels, values, color="#2563eb")


class YearlyExpenseChart(_BaseChart):
    """Bar chart showing expenses grouped by year."""

    def __init__(self) -> None:
        super().__init__("Yearly Expenses")

    def refresh(self, yearly_data: list[tuple[str, float]]) -> None:
        if not yearly_data:
            labels, values = [], []
        else:
            labels, values = zip(*yearly_data)
            labels, values = list(labels), list(values)
        self.render(labels, values, color="#16a34a")


class ReportsPage(QWidget):
    """
    Reports page combining the monthly and yearly expense charts
    side by side. A Controller calls refresh_monthly()/refresh_yearly()
    with real data fetched from the database layer.
    """

    def __init__(self) -> None:
        super().__init__()

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(24, 24, 24, 24)
        outer_layout.setSpacing(16)

        heading = QLabel("Expense Reports")
        heading.setStyleSheet("font-size: 20px; font-weight: 700; color: #111827;")
        outer_layout.addWidget(heading)

        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(16)

        self.monthly_chart = MonthlyExpenseChart()
        self.yearly_chart = YearlyExpenseChart()

        charts_layout.addWidget(self.monthly_chart, stretch=1)
        charts_layout.addWidget(self.yearly_chart, stretch=1)

        outer_layout.addLayout(charts_layout, stretch=1)

    # ------------------------------------------------------------------
    # Public API for Controller
    # ------------------------------------------------------------------
    def refresh_monthly(self, monthly_data: list[tuple[str, float]]) -> None:
        self.monthly_chart.refresh(monthly_data)

    def refresh_yearly(self, yearly_data: list[tuple[str, float]]) -> None:
        self.yearly_chart.refresh(yearly_data)