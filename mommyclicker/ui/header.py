"""Шапка: закат, логотип и кнопки «?», «–», «×». Картинка рисуется один раз."""

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QHBoxLayout, QPushButton, QWidget

from mommyclicker.paths import ASSETS
from mommyclicker.ui import theme


def _header_button(text: str, tip: str) -> QPushButton:
    button = QPushButton(text)
    button.setProperty("kind", "header")
    button.setFixedSize(40, 40)
    button.setCursor(Qt.PointingHandCursor)
    button.setToolTip(tip)
    return button


class Header(QWidget):
    help_clicked = Signal()
    collapse_clicked = Signal()
    close_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(theme.HEADER_HEIGHT)
        self._picture = None

        help_button = _header_button("?", "Как пользоваться")
        help_button.clicked.connect(self.help_clicked)
        collapse = _header_button("–", "Свернуть в полоску")
        collapse.clicked.connect(self.collapse_clicked)
        close = _header_button("×", "Закрыть программу")
        close.clicked.connect(self.close_clicked)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 10, 0)
        layout.setSpacing(6)
        layout.addStretch()
        layout.addWidget(help_button)
        layout.addWidget(collapse)
        layout.addWidget(close)

    def paintEvent(self, event):
        ratio = self.devicePixelRatioF()
        if self._picture is None or self._picture.devicePixelRatio() != ratio:
            self._picture = self._draw(ratio)
        QPainter(self).drawPixmap(0, 0, self._picture)

    def _draw(self, ratio: float) -> QPixmap:
        w, h = self.width(), self.height()
        picture = QPixmap(round(w * ratio), round(h * ratio))
        picture.setDevicePixelRatio(ratio)
        picture.fill(Qt.transparent)

        p = QPainter(picture)
        p.setRenderHint(QPainter.Antialiasing)

        # Скругляем только верхние углы — под скругление окна.
        clip = QPainterPath()
        radius = theme.RADIUS - 1
        clip.addRoundedRect(QRectF(0, 0, w, h + radius), radius, radius)
        p.setClipPath(clip)

        sky = QLinearGradient(0, 0, 0, h)
        sky.setColorAt(0, QColor(theme.SKY_TOP))
        sky.setColorAt(1, QColor(theme.SKY_BOTTOM))
        p.fillRect(0, 0, w, h, sky)

        p.setPen(Qt.NoPen)
        p.setBrush(QColor(theme.SUN))
        p.drawEllipse(QRectF(250 - 22, h - 22, 44, 44))

        # Холм — та же кривая, что в дизайне (viewBox 340 × 64).
        sx = w / 340
        hill = QPainterPath()
        hill.moveTo(0, 56)
        hill.cubicTo(80 * sx, 46, 160 * sx, 52, 240 * sx, 54)
        hill.cubicTo(320 * sx, 56, 320 * sx, 46, 340 * sx, 50)
        hill.lineTo(w, h)
        hill.lineTo(0, h)
        hill.closeSubpath()
        p.setBrush(QColor(theme.HILL))
        p.drawPath(hill)

        QSvgRenderer(str(ASSETS / "logo.svg")).render(p, QRectF(16, 12, 40, 40))

        p.setPen(QColor(theme.TEXT))
        p.setFont(theme.font(20, 800))
        p.drawText(QRectF(65, 13, 120, 22), Qt.AlignLeft | Qt.AlignVCenter, "mommy")
        small = theme.font(12, 700)
        small.setLetterSpacing(small.SpacingType.AbsoluteSpacing, 12 * 0.16)
        p.setFont(small)
        p.setPen(QColor(theme.SUN))
        p.drawText(QRectF(65, 35, 120, 15), Qt.AlignLeft | Qt.AlignVCenter, "CLICKER")
        p.end()
        return picture
