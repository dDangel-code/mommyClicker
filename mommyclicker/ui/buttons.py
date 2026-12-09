"""Кнопка с подписью клавиши: «Выбрать грядку [F9]» или «Пауза / клавиша F8» в две строки."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from mommyclicker.ui import theme


def _label(text: str, size: int, weight: int) -> QLabel:
    label = QLabel(text)
    label.setFont(theme.font(size, weight))
    label.setAttribute(Qt.WA_TransparentForMouseEvents)
    return label


class KeyButton(QPushButton):
    def __init__(
        self,
        text,
        kind,
        height,
        size,
        key="",
        caption="",
        weight=800,
        caption_weight=600,
        parent=None,
    ):
        super().__init__(parent)
        self.setProperty("kind", kind)
        self.setFixedHeight(height)
        self.setCursor(Qt.PointingHandCursor)

        self.text_label = _label(text, size, weight)
        self.key_label = None
        self.caption_label = None

        if caption:
            # Две строки: крупно действие, под ним мелко клавиша.
            layout = QVBoxLayout(self)
            layout.setSpacing(1)
            self.caption_label = _label(caption, 13, caption_weight)
            layout.addStretch()
            layout.addWidget(self.text_label, 0, Qt.AlignHCenter)
            layout.addWidget(self.caption_label, 0, Qt.AlignHCenter)
            layout.addStretch()
        else:
            layout = QHBoxLayout(self)
            layout.setSpacing(6)
            layout.addStretch()
            layout.addWidget(self.text_label)
            if key:
                self.key_label = _label(key, 13, 600)
                self.key_label.setProperty("role", "key")
                layout.addWidget(self.key_label, 0, Qt.AlignVCenter)
            layout.addStretch()
        layout.setContentsMargins(10, 0, 10, 0)
        # Сама кнопка не знает про надписи внутри — ширину берём у раскладки.
        self.setMinimumWidth(layout.sizeHint().width())

    def set_text(self, text: str) -> None:
        self.text_label.setText(text)

    def set_caption(self, text: str) -> None:
        if self.caption_label:
            self.caption_label.setText(text)

    def setEnabled(self, enabled: bool) -> None:
        super().setEnabled(enabled)
        # На неактивной кнопке клавишу не показываем, как в дизайне.
        if self.key_label:
            self.key_label.setVisible(enabled)
