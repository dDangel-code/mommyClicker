"""Шапка: готовая картинка заката с логотипом, надпись и кнопки «?», «–», «×»."""

from __future__ import annotations

import tkinter as tk

from mommyclicker.paths import ASSETS
from mommyclicker.ui import theme

_image = None


def _picture() -> tk.PhotoImage:
    global _image
    if _image is None:
        name = f"header-{round(theme.scale * 100)}.png"
        _image = tk.PhotoImage(file=str(ASSETS / "img" / name))
    return _image


def draw(view, on_help, on_collapse, on_close) -> None:
    p = view.p
    p.image(0, 0, _picture())
    p.text(65, 25, "mommy", 20, 800, theme.TEXT)
    x = 65
    for letter in "CLICKER":  # разрядка букв, как в дизайне
        x += p.text(x, 44, letter, 12, 700, theme.SUN) + 1.9

    buttons = [
        ("help", "?", "Как пользоваться", on_help),
        ("collapse", "–", "Свернуть в полоску", on_collapse),
        ("close", "×", "Закрыть программу", on_close),
    ]
    for i, (name, glyph, tip, action) in enumerate(buttons):
        left = 196 + i * 46
        color = theme.YELLOW if view.is_hover(name) else theme.TEXT
        p.text(left + 20, 33, glyph, 20, 800, color, anchor="center")
        view.add_area(name, left, 13, 40, 40, action, tip)
