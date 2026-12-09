"""Шаг 1: выбор грядки."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QLabel

from mommyclicker.ui import theme
from mommyclicker.ui.buttons import KeyButton
from mommyclicker.ui.step_card import StepCard

HINT = (
    "Уменьшите масштаб игры до самого мелкого. Потом щёлкните по "
    f"<b style='color:{theme.TEXT}'>первой</b> и <b style='color:{theme.TEXT}'>последней</b>"
    " клетке поля."
)
TIP = "Щёлкнуть по центру первой и последней клетки"


class FieldStep(StepCard):
    select_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(1, "Выберите грядку", parent)

        hint = QLabel(HINT)
        hint.setProperty("role", "hint")
        hint.setWordWrap(True)

        select = KeyButton("Выбрать грядку", "select", 52, 18, key="F9")
        select.setToolTip(TIP)
        select.clicked.connect(self.select_clicked)

        self.body_layout.addWidget(hint)
        self.body_layout.addWidget(select)

        self.again = KeyButton("Заново", "outline", 44, 15, key="F9", weight=700)
        self.again.setToolTip(TIP)
        self.again.clicked.connect(self.select_clicked)
        self.head.addWidget(self.again)

    def show_empty(self) -> None:
        self.title_label.setText("Выберите грядку")
        self.set_state("active")
        self.again.hide()

    def show_chosen(self, cols: int, rows: int) -> None:
        self.title_label.setText("Грядка")
        self.set_state("done", f"выбрано {cols} × {rows}")
        self.body.hide()
        self.again.show()
