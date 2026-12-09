"""Выбор грядки: затемнение экрана и два щелчка. Esc или правый клик — отмена."""

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QCursor, QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import QWidget

from mommyclicker.core import mouse
from mommyclicker.ui import theme

PROMPTS = [
    "Щёлкните по центру первой клетки",
    "Теперь по центру последней клетки",
]


class SelectOverlay(QWidget):
    selected = Signal(tuple, tuple)  # первая и последняя клетка, физические пиксели
    cancelled = Signal()

    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setCursor(Qt.CrossCursor)
        self.first = None  # физические координаты первой клетки
        self.first_local = None  # она же на этом окне, для рисования
        self.finished = False

        screen = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
        self.setGeometry(screen.geometry())

    def start(self) -> None:
        self.show()
        self.raise_()
        self.activateWindow()

    def cancel(self) -> None:
        if not self.finished:
            self.finished = True
            self.cancelled.emit()
            self.close()

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self.cancel()
            return
        if event.button() != Qt.LeftButton or self.finished:
            return
        # Точку берём у Windows: она сразу в физических пикселях, без пересчёта.
        point = mouse.cursor_pos()
        if self.first is None:
            self.first = point
            self.first_local = event.position()
            self.update()
        else:
            self.finished = True
            self.selected.emit(self.first, point)
            self.close()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.cancel()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(0, 0, 0, 110))

        if self.first_local is not None:
            self._draw_point(p, self.first_local)

        # Крупная подсказка сверху по центру.
        text = PROMPTS[0 if self.first is None else 1]
        p.setFont(theme.font(28, 800))
        width = p.fontMetrics().horizontalAdvance(text) + 64
        box = QRectF((self.width() - width) / 2, 48, width, 72)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(theme.BG))
        p.drawRoundedRect(box, 18, 18)
        p.setPen(QColor(theme.YELLOW))
        p.drawText(box.adjusted(0, 0, 0, -22), Qt.AlignCenter, text)
        p.setFont(theme.font(16, 600))
        p.setPen(QColor(theme.MUTED))
        p.drawText(box.adjusted(0, 40, 0, 0), Qt.AlignHCenter, "Esc или правый клик — отмена")

    def _draw_point(self, p: QPainter, at: QPointF) -> None:
        p.setPen(QPen(QColor(theme.BG), 3))
        p.setBrush(QColor(theme.YELLOW))
        p.drawEllipse(at, 9, 9)
