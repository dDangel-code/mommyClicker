"""Шаг 2: проверка точек и кнопки «Реже» / «Чаще»."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QPushButton

from mommyclicker.ui.step_card import StepCard
from mommyclicker.ui.words import plural


class PointsStep(StepCard):
    sparser = Signal()
    denser = Signal()

    def __init__(self, parent=None):
        super().__init__(2, "Проверьте точки", parent)

        less = QPushButton("− Реже точки")
        less.setToolTip("Если точки стоят между растениями")
        less.clicked.connect(self.sparser)
        more = QPushButton("+ Чаще точки")
        more.setToolTip("Если у некоторых растений нет точки")
        more.clicked.connect(self.denser)

        row = QHBoxLayout()
        row.setSpacing(6)
        for button in (less, more):
            button.setFixedHeight(40)
            button.setCursor(Qt.PointingHandCursor)
            row.addWidget(button)
        self.body_layout.addLayout(row)

    def show_waiting(self) -> None:
        self.title_label.setText("Проверьте точки")
        self.set_state("waiting")

    def show_points(self, count: int) -> None:
        self.title_label.setText("Точки на месте?")
        self.set_state("done", f"{count} {plural(count, 'точка', 'точки', 'точек')}")
