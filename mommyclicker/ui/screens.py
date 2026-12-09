"""Координаты Qt ↔ физические пиксели (клики идут в физических).

У экрана в Qt левый верхний угол физический, а размер поделён на масштаб Windows.
"""

from PySide6.QtCore import QPoint, QRect
from PySide6.QtGui import QGuiApplication, QScreen


def physical_rect(screen: QScreen) -> QRect:
    g = screen.geometry()
    ratio = screen.devicePixelRatio()
    return QRect(g.x(), g.y(), round(g.width() * ratio), round(g.height() * ratio))


def screen_at_physical(x: int, y: int) -> QScreen:
    for screen in QGuiApplication.screens():
        if physical_rect(screen).contains(x, y):
            return screen
    return QGuiApplication.primaryScreen()


def to_physical(point: QPoint) -> tuple[int, int]:
    screen = QGuiApplication.screenAt(point) or QGuiApplication.primaryScreen()
    g = screen.geometry()
    ratio = screen.devicePixelRatio()
    return round(g.x() + (point.x() - g.x()) * ratio), round(g.y() + (point.y() - g.y()) * ratio)


def to_logical(screen: QScreen, x: int, y: int) -> QPoint:
    g = screen.geometry()
    ratio = screen.devicePixelRatio()
    return QPoint(round(g.x() + (x - g.x()) / ratio), round(g.y() + (y - g.y()) / ratio))


def physical_window_rect(rect: QRect) -> QRect:
    """Прямоугольник окна (в координатах Qt) в физических пикселях."""
    left, top = to_physical(rect.topLeft())
    right, bottom = to_physical(rect.bottomRight())
    return QRect(QPoint(left, top), QPoint(right, bottom))
