"""Карточка шага. Состояния: waiting (бледная), active (жёлтая рамка), open, done (галочка)."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


def restyle(widget: QWidget) -> None:
    """Qt не перечитывает стиль сам после смены свойства — просим явно."""
    widget.style().unpolish(widget)
    widget.style().polish(widget)


class StepCard(QFrame):
    def __init__(self, number: int, title: str, parent=None):
        super().__init__(parent)
        self.setProperty("role", "card")
        self.number = number
        self.state = ""

        self.num_label = QLabel(str(number))
        self.num_label.setProperty("role", "num")
        self.num_label.setAlignment(Qt.AlignCenter)

        self.title_label = QLabel(title)
        self.title_label.setProperty("role", "title")
        self.subtitle_label = QLabel()
        self.subtitle_label.setProperty("role", "ok")
        self.subtitle_label.hide()

        texts = QVBoxLayout()
        texts.setSpacing(0)
        texts.addWidget(self.title_label)
        texts.addWidget(self.subtitle_label)

        # Строка-шапка: номер, тексты и справа место под кнопку или значение.
        self.head = QHBoxLayout()
        self.head.setSpacing(10)
        self.head.addWidget(self.num_label)
        self.head.addLayout(texts, 1)

        # Содержимое шага, которое прячется в состоянии waiting.
        self.body = QWidget()
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(0, 0, 0, 0)
        self.body_layout.setSpacing(8)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        layout.addLayout(self.head)
        layout.addWidget(self.body)

        self._fade = QGraphicsOpacityEffect(self)
        self._fade.setOpacity(0.5)
        self.setGraphicsEffect(self._fade)

    def set_state(self, state: str, subtitle: str = "") -> None:
        self.state = state
        done = state == "done"
        self.num_label.setText("✓" if done else str(self.number))
        self.num_label.setProperty("state", state)
        self.setProperty("active", state == "active")
        self.subtitle_label.setText(subtitle)
        self.subtitle_label.setVisible(bool(subtitle))
        self.body.setVisible(state != "waiting")
        self._fade.setEnabled(state == "waiting")
        restyle(self.num_label)
        restyle(self)
