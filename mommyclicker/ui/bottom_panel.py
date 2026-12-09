"""Нижний блок окна: сколько клеток, прогресс и главные кнопки. Меняется по состоянию сбора."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from mommyclicker.ui import theme
from mommyclicker.ui.buttons import KeyButton
from mommyclicker.ui.words import duration, plural

KEYS_HINT = "F8 — старт и пауза · Esc — стоп · F9 — грядка"
RUN_HINT = "Срочно: Esc или мышку в левый верхний угол"
AGAIN_HINT = "F8 — ещё раз эту же грядку"


class BottomPanel(QWidget):
    start_clicked = Signal()
    pause_clicked = Signal()
    stop_clicked = Signal()
    new_field_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.status = QLabel()
        self.status.setProperty("role", "status")
        self.eta = QLabel()
        self.eta.setProperty("role", "small")
        status_row = QHBoxLayout()
        status_row.addWidget(self.status, 1, Qt.AlignBottom)
        status_row.addWidget(self.eta, 0, Qt.AlignBottom)

        self.progress = QProgressBar()
        self.progress.setFixedHeight(14)
        self.progress.setTextVisible(False)

        self.start = KeyButton("▶ Начать сбор", "primary", 60, 20, key="F8")
        self.start.clicked.connect(self.start_clicked)

        self.pause = KeyButton("❚❚ Пауза", "primary", 60, 18, caption="клавиша F8")
        self.pause.clicked.connect(self.pause_clicked)
        stop = KeyButton("■ Стоп", "stop", 60, 18, caption="клавиша Esc")
        stop.clicked.connect(self.stop_clicked)
        running = QWidget()
        running_row = QHBoxLayout(running)
        running_row.setContentsMargins(0, 0, 0, 0)
        running_row.setSpacing(10)
        running_row.addWidget(self.pause)
        running_row.addWidget(stop)

        new_field = KeyButton("Новая грядка", "primary", 60, 20, key="F9")
        new_field.clicked.connect(self.new_field_clicked)

        self.buttons = QStackedWidget()
        self.buttons.setFixedHeight(60)
        for page in (self.start, running, new_field):
            self.buttons.addWidget(page)

        self.hint = QLabel()
        self.hint.setProperty("role", "small")
        self.hint.setAlignment(Qt.AlignCenter)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addLayout(status_row)
        layout.addWidget(self.progress)
        layout.addWidget(self.buttons)
        layout.addWidget(self.hint)

    def show_empty(self) -> None:
        self.status.setText(f"<span style='color:{theme.MUTED}'>Сначала выберите грядку</span>")
        self.eta.clear()
        self.progress.setValue(0)
        self.start.setEnabled(False)
        self.buttons.setCurrentIndex(0)
        self.hint.setText(KEYS_HINT)

    def show_ready(self, count: int, seconds: float) -> None:
        cells = plural(count, "клетка", "клетки", "клеток")
        self.status.setText(f"Готово к сбору: {theme.big_number(count)} {cells}")
        self.eta.setText(f"≈ {duration(seconds)}")
        self.progress.setValue(0)
        self.start.setEnabled(True)
        self.buttons.setCurrentIndex(0)
        self.hint.setText(KEYS_HINT)

    def show_countdown(self, seconds_left: int) -> None:
        self.status.setText(f"Старт через {theme.big_number(seconds_left)}")
        self.eta.setText("уберите руку с мышки")
        self.progress.setValue(0)
        self.pause.set_text("❚❚ Пауза")
        self.buttons.setCurrentIndex(1)
        self.hint.setText(RUN_HINT)

    def show_running(self, done: int, total: int, seconds_left: float, paused: bool) -> None:
        self.status.setText(f"Собрано {theme.big_number(done)} из {total}")
        self.eta.setText("на паузе" if paused else f"осталось ≈ {duration(seconds_left)}")
        self.progress.setMaximum(total)
        self.progress.setValue(done)
        self.pause.set_text("▶ Дальше" if paused else "❚❚ Пауза")
        self.buttons.setCurrentIndex(1)
        self.hint.setText(RUN_HINT)

    def show_finished(self, done: int, total: int, reason: str) -> None:
        self.status.setText(f"Собрано {theme.big_number(done)} из {total}")
        self.eta.setText(reason)
        self.progress.setMaximum(total)
        self.progress.setValue(done)
        self.buttons.setCurrentIndex(2)
        self.hint.setText(AGAIN_HINT)
