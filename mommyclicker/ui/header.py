"""Шапка: картинка фермы по времени года с логотипом, надпись и кнопки «?», «–», «×»."""

from __future__ import annotations

import datetime
import tkinter as tk

from mommyclicker.paths import ASSETS
from mommyclicker.ui import theme

SEASONS = {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring"}
SEASONS.update({6: "summer", 7: "summer", 8: "summer", 9: "autumn", 10: "autumn", 11: "autumn"})

_image = None


def season(month: int) -> str:
    return SEASONS[month]


def _picture() -> tk.PhotoImage:
    global _image
    if _image is None:
        name = f"header-{season(datetime.date.today().month)}-{round(theme.scale * 100)}.png"
        _image = tk.PhotoImage(file=str(ASSETS / "img" / name))
    return _image


def draw(view, on_help, on_collapse, on_close) -> None:
    p = view.p
    p.image(0, 0, _picture())
    p.text(65, 25, "mommy", 20, 800, theme.CREAM)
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
        color = theme.YELLOW if view.is_hover(name) else theme.CREAM
        p.text(left + 20, 33, glyph, 18, 600, color, anchor="center")
        view.add_area(name, left, 13, 40, 40, action, tip)
