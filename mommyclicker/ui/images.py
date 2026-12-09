"""Сглаженные картинки: углы скруглений, кружки и значки.

Tk рисует фигуры без сглаживания, поэтому края считаются здесь один раз и кэшируются.
Фигура задаётся функцией расстояния: меньше нуля — внутри.
"""

from __future__ import annotations

import math
import tkinter as tk

SAMPLES = 4  # 4 × 4 проверки на пиксель у края фигуры
_cache = {}


def _rgb(color: str) -> tuple:
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def _coverage(shape, x: int, y: int) -> float:
    """Какая доля пикселя внутри фигуры. Подробно считаем только у края."""
    d = shape(x + 0.5, y + 0.5)
    if d <= -0.75:
        return 1.0
    if d >= 0.75:
        return 0.0
    step = 1 / SAMPLES
    hits = 0
    for i in range(SAMPLES):
        for j in range(SAMPLES):
            if shape(x + (i + 0.5) * step, y + (j + 0.5) * step) < 0:
                hits += 1
    return hits / (SAMPLES * SAMPLES)


def render(width: int, height: int, bg: str, layers: list) -> tk.PhotoImage:
    """Картинка из слоёв [(цвет, фигура), ...] снизу вверх поверх цвета bg."""
    base = _rgb(bg)
    layers = [(_rgb(color), shape) for color, shape in layers]
    rows = []
    for y in range(height):
        row = []
        for x in range(width):
            r, g, b = base
            for (cr, cg, cb), shape in layers:
                a = _coverage(shape, x, y)
                if a:
                    r, g, b = r + (cr - r) * a, g + (cg - g) * a, b + (cb - b) * a
            row.append("#%02x%02x%02x" % (round(r), round(g), round(b)))
        rows.append("{" + " ".join(row) + "}")
    image = tk.PhotoImage(width=width, height=height)
    image.put(" ".join(rows))
    return image


def cached(key, make) -> tk.PhotoImage:
    if key not in _cache:
        _cache[key] = make()
    return _cache[key]


# --- Фигуры ---


def circle(cx: float, cy: float, r: float):
    return lambda x, y: math.hypot(x - cx, y - cy) - r


def segment(ax: float, ay: float, bx: float, by: float, half_width: float):
    """Толстая линия со скруглёнными концами."""
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy

    def shape(x, y):
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / length2))
        return math.hypot(x - ax - t * dx, y - ay - t * dy) - half_width

    return shape


def polygon(points: list):
    """Выпуклый многоугольник."""
    area = sum(
        points[i][0] * points[i - 1][1] - points[i - 1][0] * points[i][1]
        for i in range(len(points))
    )
    sign = -1 if area > 0 else 1
    edges = []
    for i in range(len(points)):
        (x1, y1), (x2, y2) = points[i - 1], points[i]
        length = math.hypot(x2 - x1, y2 - y1)
        # Нормаль наружу.
        edges.append((x1, y1, sign * (y2 - y1) / length, -sign * (x2 - x1) / length))

    def shape(x, y):
        return max((x - x1) * nx + (y - y1) * ny for x1, y1, nx, ny in edges)

    return shape


# --- Готовые картинки ---

# Центр круга для угла: левый верхний, правый верхний, левый нижний, правый нижний.
CORNERS = ("tl", "tr", "bl", "br")


def corner(r: int, where: str, fill: str, bg: str, border: str = "", bw: int = 0):
    def make():
        cx = r if where in ("tl", "bl") else 0
        cy = r if where in ("tl", "tr") else 0
        layers = [(fill, circle(cx, cy, r))]
        if border:
            layers = [(border, circle(cx, cy, r)), (fill, circle(cx, cy, r - bw))]
        return render(r, r, bg, layers)

    return cached(("corner", r, where, fill, bg, border, bw), make)


def lip_corner(r: int, lip: int, right: bool, face: str, shadow: str, bg: str):
    """Нижний угол кнопки с гранью: кнопка и её тень, сдвинутая вниз на lip.

    Считаем обе фигуры вместе, чтобы грань шла ровной полосой по скруглению.
    """

    def make():
        cx = 0 if right else r
        return render(
            r,
            r + lip,
            bg,
            [
                (shadow, lambda x, y: math.hypot(x - cx, max(y - lip, 0.0)) - r),
                (face, lambda x, y: math.hypot(x - cx, max(y, 0.0)) - r),
            ],
        )

    return cached(("lip", r, lip, right, face, shadow, bg), make)


def dot(d: int, fill: str, bg: str, border: str = "", bw: int = 0):
    """Круг диаметром d (номер шага, точка клика)."""

    def make():
        c = d / 2
        layers = [(fill, circle(c, c, c))]
        if border:
            layers = [(border, circle(c, c, c)), (fill, circle(c, c, c - bw))]
        return render(d, d, bg, layers)

    return cached(("dot", d, fill, bg, border, bw), make)


# Значки в квадрате 16 × 16.
ICONS = {
    "play": [polygon([(4, 2.5), (13.5, 8), (4, 13.5)])],
    "pause": [
        polygon([(3, 2.5), (6.6, 2.5), (6.6, 13.5), (3, 13.5)]),
        polygon([(9.4, 2.5), (13, 2.5), (13, 13.5), (9.4, 13.5)]),
    ],
    "stop": [polygon([(2.5, 2.5), (13.5, 2.5), (13.5, 13.5), (2.5, 13.5)])],
    "check": [segment(3, 8.5, 6.5, 12, 1.3), segment(6.5, 12, 13, 4.5, 1.3)],
    "chevron": [segment(4, 6, 8, 10, 1.1), segment(8, 10, 12, 6, 1.1)],
}


def icon(name: str, size: int, color: str, bg: str):
    def make():
        k = 16 / size
        layers = [(color, lambda x, y, s=shape: s(x * k, y * k) / k) for shape in ICONS[name]]
        return render(size, size, bg, layers)

    return cached(("icon", name, size, color, bg), make)
