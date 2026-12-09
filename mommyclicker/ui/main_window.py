"""Главное окно: всегда поверх игры, не забирает фокус. Связывает шаги, оверлеи и движок."""

from PySide6.QtCore import QPoint, QRect, QRectF, QSettings, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QGraphicsOpacityEffect,
    QMessageBox,
    QStackedLayout,
    QVBoxLayout,
    QWidget,
)

from mommyclicker import __version__
from mommyclicker.changelog import notes
from mommyclicker.core.engine import Engine, State, estimate_seconds
from mommyclicker.core.geometry import MAX_CELLS_WITHOUT_WARNING, change_density, make_grid
from mommyclicker.ui import theme
from mommyclicker.ui.bottom_panel import BottomPanel
from mommyclicker.ui.header import Header
from mommyclicker.ui.points_overlay import PointsOverlay
from mommyclicker.ui.screens import physical_window_rect
from mommyclicker.ui.select_overlay import SelectOverlay
from mommyclicker.ui.step_field import FieldStep
from mommyclicker.ui.step_points import PointsStep
from mommyclicker.ui.step_speed import SpeedStep
from mommyclicker.ui.strip import Strip

HELP_TEXT = """\
1. Уменьшите масштаб игры до самого мелкого.

2. Нажмите «Выбрать грядку» (F9). Щёлкните по центру первой клетки поля, потом по центру последней.

3. Посмотрите на жёлтые точки поверх игры. Точки стоят между растениями — нажмите «Реже точки». \
У части растений нет точки — «Чаще точки».

4. Нажмите «Начать сбор» (F8). Через 3 секунды программа начнёт щёлкать сама.

Остановить: клавиша Esc или мышку в левый верхний угол экрана."""

WARNING_TEXT = """\
Некоторые игры запрещают автокликеры в своих правилах, за это могут заблокировать.

Пользуйтесь программой на свой риск."""


class MainWindow(QWidget):
    # Клавиши приходят из чужого потока, сигнал переносит их в поток окна.
    key_pressed = Signal(str)

    def __init__(self):
        super().__init__(
            None,
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus,
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setWindowTitle("mommyClicker")

        self.settings = QSettings("mommyClicker", "mommyClicker")
        self.engine = Engine()
        self.grid = None
        self.selecting = None  # окно выбора грядки, пока оно открыто
        self.collapsed = False
        self.auto_collapsed = False  # свернулись сами на время сбора
        self.click_through = False
        self.was_busy = False
        self.show_result = False  # внизу итог прошлого сбора вместо «Готово к сбору»
        self.drag_offset = None

        self.points_overlay = PointsOverlay()

        # Полный вид: шапка, три шага и нижний блок.
        self.header = Header()
        self.field_step = FieldStep()
        self.points_step = PointsStep()
        self.speed_step = SpeedStep(
            int(self.settings.value("pause_ms", 150)), int(self.settings.value("clicks", 1))
        )
        self.bottom = BottomPanel()

        self.steps = QWidget()
        steps_layout = QVBoxLayout(self.steps)
        steps_layout.setContentsMargins(0, 0, 0, 0)
        steps_layout.setSpacing(8)
        for step in (self.field_step, self.points_step, self.speed_step):
            steps_layout.addWidget(step)
        self.steps_fade = QGraphicsOpacityEffect(self.steps)
        self.steps_fade.setOpacity(0.4)
        self.steps_fade.setEnabled(False)
        self.steps.setGraphicsEffect(self.steps_fade)

        content = QVBoxLayout()
        content.setContentsMargins(14, 10, 14, 10)
        content.setSpacing(8)
        content.addWidget(self.steps)
        content.addStretch()
        content.addWidget(self.bottom)

        full = QWidget()
        full_layout = QVBoxLayout(full)
        full_layout.setContentsMargins(0, 0, 0, 0)
        full_layout.setSpacing(0)
        full_layout.addWidget(self.header)
        full_layout.addLayout(content, 1)

        self.strip = Strip()

        self.pages = QStackedLayout()
        self.pages.addWidget(full)
        self.pages.addWidget(self.strip)
        root = QVBoxLayout(self)
        root.setContentsMargins(1, 1, 1, 1)  # место под рамку окна
        root.addLayout(self.pages)

        self.header.help_clicked.connect(self.show_help)
        self.header.collapse_clicked.connect(lambda: self.set_collapsed(True))
        self.header.close_clicked.connect(self.quit)
        self.field_step.select_clicked.connect(self.select_field)
        self.points_step.sparser.connect(lambda: self.change_density(-1))
        self.points_step.denser.connect(lambda: self.change_density(+1))
        self.speed_step.changed.connect(self.on_speed_changed)
        self.bottom.start_clicked.connect(self.start)
        self.bottom.pause_clicked.connect(self.engine.toggle_pause)
        self.bottom.stop_clicked.connect(lambda: self.engine.stop("остановлено"))
        self.bottom.new_field_clicked.connect(self.select_field)
        self.strip.pause_clicked.connect(self.engine.toggle_pause)
        self.strip.stop_clicked.connect(lambda: self.engine.stop("остановлено"))
        self.strip.expand_clicked.connect(lambda: self.set_collapsed(False))
        self.key_pressed.connect(self.on_key)

        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.tick)

        self.setFixedSize(theme.WIDTH, theme.HEIGHT)
        self.move(self.saved_position())
        self.refresh()

    # --- Позиция окна и перетаскивание за шапку ---

    def saved_position(self) -> QPoint:
        pos = self.settings.value("pos")
        if isinstance(pos, QPoint) and QGuiApplication.screenAt(pos + QPoint(20, 20)):
            return pos
        area = QGuiApplication.primaryScreen().availableGeometry()
        return QPoint(area.right() - theme.WIDTH - 16, area.top() + 16)

    def mousePressEvent(self, event):
        in_header = event.position().y() < theme.HEADER_HEIGHT or self.collapsed
        if event.button() == Qt.LeftButton and in_header:
            self.drag_offset = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None:
            self.move(event.globalPosition().toPoint() - self.drag_offset)

    def mouseReleaseEvent(self, event):
        if self.drag_offset is not None:
            self.drag_offset = None
            self.settings.setValue("pos", self.pos())

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(theme.BORDER), 1))
        p.setBrush(QColor(theme.BG))
        radius = theme.STRIP_RADIUS if self.collapsed else theme.RADIUS
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), radius, radius)

    # --- Состояния экрана ---

    def refresh(self) -> None:
        """Перерисовать шаги и нижний блок под текущее состояние (не во время сбора)."""
        if self.grid is None:
            self.field_step.show_empty()
            self.points_step.show_waiting()
            self.speed_step.show_waiting()
            self.bottom.show_empty()
            self.strip.show_idle(0)
            return
        count = self.grid.count
        self.field_step.show_chosen(self.grid.cols, self.grid.rows)
        self.points_step.show_points(count)
        self.speed_step.show_open()
        if self.show_result:
            self.bottom.show_finished(self.engine.done, self.engine.total, self.engine.stop_reason)
        else:
            seconds = estimate_seconds(count, self.speed_step.pause_ms, self.speed_step.clicks)
            self.bottom.show_ready(count, seconds)
        self.strip.show_idle(count)

    def set_collapsed(self, collapsed: bool) -> None:
        self.collapsed = collapsed
        self.pages.setCurrentIndex(1 if collapsed else 0)
        self.setFixedSize(theme.WIDTH, theme.STRIP_HEIGHT if collapsed else theme.HEIGHT)
        if not collapsed:
            self.auto_collapsed = False
        self.update()

    def set_click_through(self, on: bool) -> None:
        """Окно пропускает клики насквозь — если полоска всё равно лежит на грядке."""
        if self.click_through == on:
            return
        self.click_through = on
        self.setWindowFlag(Qt.WindowTransparentForInput, on)
        self.show()  # после смены флагов Qt прячет окно

    # --- Грядка ---

    def select_field(self) -> None:
        if self.engine.busy or self.selecting:
            return
        self.points_overlay.hide()
        self.selecting = SelectOverlay()
        self.selecting.selected.connect(self.on_field_selected)
        self.selecting.cancelled.connect(self.on_select_cancelled)
        self.selecting.start()

    def on_field_selected(self, first, last) -> None:
        self.selecting = None
        self.show_result = False
        self.grid = make_grid(first, last)
        self.show_points()
        self.refresh()

    def on_select_cancelled(self) -> None:
        self.selecting = None
        if self.grid:
            self.show_points()

    def change_density(self, delta: int) -> None:
        if self.grid is None or self.engine.busy:
            return
        self.grid = change_density(self.grid, delta)
        self.show_result = False
        self.show_points()
        self.refresh()

    def show_points(self) -> None:
        self.points_overlay.set_grid(self.grid)
        self.points_overlay.show()

    def on_speed_changed(self) -> None:
        self.settings.setValue("pause_ms", self.speed_step.pause_ms)
        self.settings.setValue("clicks", self.speed_step.clicks)
        if not self.engine.busy:
            self.refresh()

    # --- Сбор ---

    def start(self) -> None:
        if self.grid is None or self.engine.busy or self.selecting:
            return
        count = self.grid.count
        if count > MAX_CELLS_WITHOUT_WARNING:
            answer = QMessageBox.question(
                self,
                "Очень большая грядка",
                f"В грядке {count} клеток. Это долго. Всё равно начать?",
            )
            if answer != QMessageBox.Yes:
                return

        self.points_overlay.hide()
        self.steps.setEnabled(False)
        self.steps_fade.setEnabled(True)
        if self.overlaps_grid():
            self.auto_collapsed = True
            self.set_collapsed(True)
            if self.overlaps_grid():
                self.set_click_through(True)

        self.engine.start(self.grid.points(), self.speed_step.pause_ms, self.speed_step.clicks)
        self.was_busy = True
        self.tick()
        self.timer.start()

    def overlaps_grid(self) -> bool:
        """Лежит ли окно на грядке: тогда клики попадали бы в окно, а не в игру."""
        xs = [x for x, _ in (self.grid.first, self.grid.last)]
        ys = [y for _, y in (self.grid.first, self.grid.last)]
        field = QRect(QPoint(min(xs), min(ys)), QPoint(max(xs), max(ys))).adjusted(-20, -20, 20, 20)
        return physical_window_rect(self.frameGeometry()).intersects(field)

    def tick(self) -> None:
        engine = self.engine
        if engine.busy:
            paused = engine.state == State.PAUSED
            if engine.state == State.COUNTDOWN:
                self.bottom.show_countdown(engine.countdown)
            else:
                left = estimate_seconds(
                    engine.total - engine.done, self.speed_step.pause_ms, self.speed_step.clicks
                )
                self.bottom.show_running(engine.done, engine.total, left, paused)
            self.strip.show_running(engine.done, engine.total, paused)
        elif self.was_busy:
            self.on_finished()

    def on_finished(self) -> None:
        self.timer.stop()
        self.was_busy = False
        self.show_result = True
        self.set_click_through(False)
        if self.auto_collapsed:
            self.set_collapsed(False)
        self.steps.setEnabled(True)
        self.steps_fade.setEnabled(False)
        self.show_points()
        self.refresh()

    # --- Клавиши, помощь, выход ---

    def on_key(self, key: str) -> None:
        if key == "esc":
            if self.selecting:
                self.selecting.cancel()
            else:
                self.engine.stop("остановлено клавишей Esc")
        elif key == "f9":
            self.select_field()
        elif key == "f8":
            if self.engine.busy:
                self.engine.toggle_pause()
            else:
                self.start()

    def show_help(self) -> None:
        box = QMessageBox(self)
        box.setWindowTitle("Как пользоваться")
        box.setText(f"{HELP_TEXT}\n\nВерсия {__version__}")
        news = box.addButton("Что нового", QMessageBox.ActionRole)
        box.addButton("Понятно", QMessageBox.AcceptRole)
        box.exec()
        if box.clickedButton() is news:
            self.show_news()

    def show_news(self) -> None:
        box = QMessageBox(self)
        box.setWindowTitle(f"Что нового в версии {__version__}")
        box.setTextFormat(Qt.MarkdownText)
        box.setText(notes(__version__) or "Пока ничего не записано.")
        box.exec()

    def show_startup_messages(self) -> None:
        """Первый запуск — предупреждение о правилах игр. После обновления — «Что нового»."""
        if not self.settings.value("warned", False, type=bool):
            QMessageBox.warning(self, "Перед началом", WARNING_TEXT)
            self.settings.setValue("warned", True)
        elif self.settings.value("seen_version", "") != __version__:
            self.show_news()
        self.settings.setValue("seen_version", __version__)

    def quit(self) -> None:
        self.engine.stop()
        QApplication.quit()
