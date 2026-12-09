"""Шаг 3: скорость кликов — готовые варианты, точная пауза и одинарный или двойной клик."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QPushButton

from mommyclicker.ui.buttons import KeyButton
from mommyclicker.ui.step_card import StepCard
from mommyclicker.ui.words import seconds_text

PRESETS = [("Медленно", 300), ("Обычно", 150), ("Быстро", 60)]
MIN_PAUSE = 30
MAX_PAUSE = 3000


def next_pause(ms: int, direction: int) -> int:
    """Шаг кнопок «−» и «+»: мелкий для коротких пауз, крупнее для длинных."""
    border = ms if direction > 0 else ms - 1
    step = 10 if border < 200 else 50 if border < 1000 else 100
    return max(MIN_PAUSE, min(MAX_PAUSE, ms + direction * step))


def _small_button(text: str, kind: str = "") -> QPushButton:
    button = QPushButton(text)
    button.setFixedHeight(40)
    button.setCursor(Qt.PointingHandCursor)
    if kind:
        button.setProperty("kind", kind)
    return button


class SpeedStep(StepCard):
    changed = Signal()

    def __init__(self, pause_ms: int, clicks: int, parent=None):
        super().__init__(3, "Скорость кликов", parent)
        self.pause_ms = pause_ms
        self.clicks = clicks

        # В свёрнутом виде справа видно, какая скорость выбрана.
        self.summary = QLabel()
        self.summary.setProperty("role", "hint")
        self.head.addWidget(self.summary)

        presets = QGridLayout()
        presets.setSpacing(6)
        self.preset_buttons = []
        for i, (name, ms) in enumerate(PRESETS):
            button = KeyButton(
                name, "choice", 48, 14, caption=seconds_text(ms), weight=700, caption_weight=500
            )
            button.caption_label.setProperty("role", "caption")
            button.setCheckable(True)
            button.clicked.connect(lambda _=False, ms=ms: self._set_pause(ms))
            presets.addWidget(button, 0, i)
            self.preset_buttons.append((button, ms))
        self.body_layout.addLayout(presets)

        pause_row = QHBoxLayout()
        pause_row.setSpacing(6)
        pause_label = QLabel("Пауза между кликами")
        pause_label.setProperty("role", "label")
        pause_label.setWordWrap(True)
        minus = _small_button("−", "step")
        minus.setFixedWidth(40)
        minus.setToolTip("Меньше пауза — быстрее сбор")
        minus.clicked.connect(lambda: self._set_pause(next_pause(self.pause_ms, -1)))
        self.pause_value = QLabel()
        self.pause_value.setProperty("role", "value")
        self.pause_value.setFixedWidth(74)
        self.pause_value.setAlignment(Qt.AlignCenter)
        plus = _small_button("+", "step")
        plus.setFixedWidth(40)
        plus.setToolTip("Больше пауза — если игра не успевает за кликами")
        plus.clicked.connect(lambda: self._set_pause(next_pause(self.pause_ms, +1)))
        pause_row.addWidget(pause_label, 1)
        pause_row.addWidget(minus)
        pause_row.addWidget(self.pause_value)
        pause_row.addWidget(plus)
        self.body_layout.addLayout(pause_row)

        clicks_row = QHBoxLayout()
        clicks_row.setSpacing(6)
        clicks_label = QLabel("Нажимать")
        clicks_label.setProperty("role", "label")
        self.once = _small_button("1 раз", "choice")
        self.twice = _small_button("2 раза", "choice")
        self.once.setToolTip("Один щелчок по каждой клетке")
        self.twice.setToolTip("Двойной щелчок — если игра собирает только так")
        for button, count in ((self.once, 1), (self.twice, 2)):
            button.setCheckable(True)
            button.clicked.connect(lambda _=False, count=count: self._set_clicks(count))
        clicks_row.addWidget(clicks_label, 1)
        clicks_row.addWidget(self.once)
        clicks_row.addWidget(self.twice)
        self.body_layout.addLayout(clicks_row)

        self._refresh()

    def show_waiting(self) -> None:
        self.set_state("waiting")
        self.summary.show()

    def show_open(self) -> None:
        self.set_state("open")
        self.summary.hide()

    def _set_pause(self, ms: int) -> None:
        self.pause_ms = ms
        self._refresh()
        self.changed.emit()

    def _set_clicks(self, count: int) -> None:
        self.clicks = count
        self._refresh()
        self.changed.emit()

    def _refresh(self) -> None:
        name = f"{self.pause_ms} мс"
        for button, ms in self.preset_buttons:
            button.setChecked(ms == self.pause_ms)
            if ms == self.pause_ms:
                name = button.text_label.text()
        self.summary.setText(name)
        self.pause_value.setText(f"{self.pause_ms} мс")
        self.once.setChecked(self.clicks == 1)
        self.twice.setChecked(self.clicks == 2)
