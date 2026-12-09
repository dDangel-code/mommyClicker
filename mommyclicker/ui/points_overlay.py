"""Точки будущих кликов поверх игры. Клики проходят сквозь окно, размер — только вокруг грядки."""

from PySide6.QtCore import QRect, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from mommyclicker.core.geometry import Grid
from mommyclicker.ui import theme
from mommyclicker.ui.screens import screen_at_physical, to_logical

MARGIN = 24  # запас вокруг крайних точек, физические пиксели
DOT = 5


class PointsOverlay(QWidget):
    def __init__(self):
        super().__init__(
            None,
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
            | Qt.WindowTransparentForInput
            | Qt.WindowDoesNotAcceptFocus,
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.points = []
        self.origin = (0, 0)  # физический левый верхний угол окна
        self.ratio = 1.0

    def set_grid(self, grid: Grid) -> None:
        self.points = grid.points()
        xs = [x for x, _ in self.points]
        ys = [y for _, y in self.points]
        left, top = min(xs) - MARGIN, min(ys) - MARGIN
        right, bottom = max(xs) + MARGIN, max(ys) + MARGIN

        screen = screen_at_physical(*grid.first)
        self.ratio = screen.devicePixelRatio()
        self.origin = (left, top)
        self.setGeometry(QRect(to_logical(screen, left, top), to_logical(screen, right, bottom)))
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        # Рисуем в физических пикселях — так точки стоят ровно там, куда будет клик.
        p.scale(1 / self.ratio, 1 / self.ratio)
        ox, oy = self.origin

        frame = QRectF(0, 0, self.width() * self.ratio, self.height() * self.ratio)
        p.setPen(QPen(QColor(theme.YELLOW), 3, Qt.DashLine))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(frame.adjusted(2, 2, -2, -2), 10, 10)

        p.setPen(QPen(QColor(theme.BG), 2))
        p.setBrush(QColor(theme.YELLOW))
        for x, y in self.points:
            p.drawEllipse(QRectF(x - ox - DOT, y - oy - DOT, DOT * 2, DOT * 2))
