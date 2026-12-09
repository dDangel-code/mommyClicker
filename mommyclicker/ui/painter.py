"""Рисование элементов дизайна на холсте. Координаты — в пикселях дизайна (при масштабе 100%)."""

from __future__ import annotations

import tkinter as tk

from mommyclicker.ui import images, theme
from mommyclicker.ui.theme import px


class Painter:
    def __init__(self, canvas: tk.Canvas):
        self.canvas = canvas
        self.tag = "static"  # метка для всех новых элементов: по ней перерисовываем часть окна

    def rect(self, x, y, w, h, color: str) -> None:
        self._rect(px(x), px(y), px(x + w), px(y + h), color)

    def _rect(self, x1, y1, x2, y2, color) -> None:
        if x2 > x1 and y2 > y1:
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, width=0, tags=self.tag)

    def _image(self, x, y, image) -> None:
        self.canvas.create_image(x, y, image=image, anchor="nw", tags=self.tag)

    def rrect(self, x, y, w, h, r, fill: str, bg: str, border: str = "", bw: float = 0) -> None:
        """Скруглённый прямоугольник, по желанию с рамкой bw внутрь."""
        x1, y1, x2, y2 = px(x), px(y), px(x + w), px(y + h)
        r = min(px(r), (x2 - x1) // 2, (y2 - y1) // 2)
        b = px(bw) if border else 0
        outer = border or fill
        self._rect(x1 + r, y1, x2 - r, y2, outer)
        self._rect(x1, y1 + r, x2, y2 - r, outer)
        if border:
            self._rect(x1 + r, y1 + b, x2 - r, y2 - b, fill)
            self._rect(x1 + b, y1 + r, x2 - b, y2 - r, fill)
        for where, cx, cy in (
            ("tl", x1, y1),
            ("tr", x2 - r, y1),
            ("bl", x1, y2 - r),
            ("br", x2 - r, y2 - r),
        ):
            self._image(cx, cy, images.corner(r, where, fill, bg, border, b))

    def lip_rrect(self, x, y, w, h, r, lip, face: str, shadow: str, bg: str) -> None:
        """Кнопка с «гранью» снизу: тень того же цвета высотой lip под лицом кнопки."""
        x1, y1, x2, y2 = px(x), px(y), px(x + w), px(y + h)
        r, lip = px(r), px(lip)
        self._image(x1, y1, images.corner(r, "tl", face, bg))
        self._image(x2 - r, y1, images.corner(r, "tr", face, bg))
        self._rect(x1 + r, y1, x2 - r, y1 + r, face)
        self._rect(x1, y1 + r, x2, y2 - r, face)
        self._rect(x1 + r, y2 - r, x2 - r, y2, face)
        self._rect(x1 + r, y2, x2 - r, y2 + lip, shadow)
        self._image(x1, y2 - r, images.lip_corner(r, lip, False, face, shadow, bg))
        self._image(x2 - r, y2 - r, images.lip_corner(r, lip, True, face, shadow, bg))

    def dot(self, x, y, d, fill: str, bg: str) -> None:
        self._image(px(x), px(y), images.dot(px(d), fill, bg))

    def icon(self, name: str, cx, cy, size, color: str, bg: str) -> None:
        s = px(size)
        self._image(px(cx) - s // 2, px(cy) - s // 2, images.icon(name, s, color, bg))

    def image(self, x, y, image) -> None:
        self._image(px(x), px(y), image)

    def text(self, x, y, text: str, size: int, weight: int, color: str, anchor: str = "w") -> float:
        """Текст по вертикальному центру y. Возвращает ширину в пикселях дизайна."""
        f = theme.font(size, weight)
        self.canvas.create_text(
            px(x), px(y), text=text, font=f, fill=color, anchor=anchor, tags=self.tag
        )
        return self.measure(text, size, weight)

    def measure(self, text: str, size: int, weight: int) -> float:
        return theme.font(size, weight).measure(text) / theme.scale

    def rich(self, x, y, width, runs: list, line_height) -> float:
        """Текст с переносом строк и разными шрифтами: runs = [(текст, size, weight, цвет)].

        Возвращает высоту в пикселях дизайна.
        """
        cx, cy = x, y
        for text, size, weight, color in runs:
            space = self.measure(" ", size, weight)
            for word in text.split():
                w = self.measure(word, size, weight)
                if cx + w > x + width and cx > x:
                    cx, cy = x, cy + line_height
                self.text(cx, cy + line_height / 2, word, size, weight, color)
                cx += w + space
        return cy + line_height - y
