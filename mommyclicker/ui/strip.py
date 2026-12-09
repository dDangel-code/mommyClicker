"""Свёрнутое окно — полоска 340 × 84: сколько осталось, «Пауза», «Стоп», «Развернуть»."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from mommyclicker.ui import theme
from mommyclicker.ui.buttons import KeyButton
from mommyclicker.ui.words import plural


class Strip(QWidget):
    pause_clicked = Signal()
    stop_clicked = Signal()
    expand_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.big = QLabel()
        self.small = QLabel()
        self.small.setProperty("role", "small")
        texts = QVBoxLayout()
        texts.setSpacing(3)
        texts.addStretch()
        texts.addWidget(self.big)
        texts.addWidget(self.small)
        texts.addStretch()

        self.pause = KeyButton("❚❚", "mini-yellow", 62, 16, caption="Пауза", caption_weight=700)
        self.pause.setFixedWidth(58)
        self.pause.setToolTip("Пауза (F8)")
        self.pause.clicked.connect(self.pause_clicked)
        self.stop = KeyButton("■", "mini-red", 62, 16, caption="Стоп", caption_weight=700)
        self.stop.setFixedWidth(58)
        self.stop.setToolTip("Стоп (Esc)")
        self.stop.clicked.connect(self.stop_clicked)

        expand = QPushButton("▾")
        expand.setProperty("kind", "expand")
        expand.setFixedSize(40, 62)
        expand.setCursor(Qt.PointingHandCursor)
        expand.setToolTip("Развернуть окно")
        expand.clicked.connect(self.expand_clicked)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 10, 10, 10)
        layout.setSpacing(8)
        layout.addLayout(texts, 1)
        layout.addWidget(self.pause)
        layout.addWidget(self.stop)
        layout.addWidget(expand)

    def show_idle(self, count: int) -> None:
        if count:
            self._set_big(count, plural(count, "клетка", "клетки", "клеток"))
            self.small.setText("готово к сбору · F8")
        else:
            self.big.setText("<span style='font-size:17px'>Грядка не выбрана</span>")
            self.small.setText("F9 — выбрать грядку")
        self.pause.hide()
        self.stop.hide()

    def show_running(self, done: int, total: int, paused: bool) -> None:
        self._set_big(total - done, "осталось")
        self.small.setText(f"из {total} {plural(total, 'клетки', 'клеток', 'клеток')}")
        self.pause.set_text("▶" if paused else "❚❚")
        self.pause.set_caption("Дальше" if paused else "Пауза")
        self.pause.show()
        self.stop.show()

    def _set_big(self, number: int, word: str) -> None:
        self.big.setText(
            f"{theme.big_number(number, 30)} "
            f"<span style=\"font-family:'{theme.families.get(700, '')}'; font-size:14px;"
            f' font-weight:700">{word}</span>'
        )
