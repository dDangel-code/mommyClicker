"""Цвета, размеры и шрифты из утверждённого дизайна. Числа дизайна живут только здесь."""

from __future__ import annotations

from tkinter import font as tkfont

# Этим цветом залито всё вне скруглений окна — Windows делает его прозрачным.
KEY = "#010203"

BG = "#2B2014"
CARD = "#3A2C1C"
CARD_SHADOW = "#221910"
BORDER = "#4A3824"
TEXT = "#FFF3DE"
MUTED = "#D9C7A8"
DISABLED_TEXT = "#B9A784"
YELLOW = "#FFC93C"
YELLOW_HOVER = "#FFD566"
YELLOW_SHADOW = "#C99A1E"
GREEN = "#8FD16B"
GREEN_DARK = "#1F2A14"
RED = "#E8483B"
RED_HOVER = "#F0605A"
RED_SHADOW = "#B5322A"
WHITE = "#FFFFFF"
SUN = "#FFD38A"

WIDTH = 340
HEIGHT = 640
STRIP_HEIGHT = 84
HEADER_HEIGHT = 64
RADIUS = 22
STRIP_RADIUS = 20
STEPS_FADE = 0.4  # яркость шагов во время сбора

# Имена начертаний Rubik так, как их видит Windows.
FAMILIES = {
    500: ("Rubik Medium", "normal"),
    600: ("Rubik SemiBold", "normal"),
    700: ("Rubik", "bold"),
    800: ("Rubik ExtraBold", "normal"),
}

# Масштаб экрана Windows: 1.0 = 100%. Все размеры дизайна умножаются на него.
scale = 1.0
_fonts = {}


def px(value: float) -> int:
    """Размер из дизайна → физические пиксели."""
    return round(value * scale)


def font(size: int, weight: int) -> tkfont.Font:
    key = (size, weight)
    if key not in _fonts:
        family, tk_weight = FAMILIES[weight]
        # Отрицательный размер в Tk — это пиксели, а не пункты.
        _fonts[key] = tkfont.Font(family=family, size=-px(size), weight=tk_weight)
    return _fonts[key]


def mix(color: str, base: str, amount: float) -> str:
    """Цвет color с непрозрачностью amount поверх base."""
    a = [int(color[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(base[i : i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a[i] * amount + b[i] * (1 - amount)) for i in range(3))
