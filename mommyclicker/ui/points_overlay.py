"""Точки будущих кликов поверх игры. Клики проходят сквозь окно, размер — только вокруг грядки."""

from __future__ import annotations

import tkinter as tk

from mommyclicker.ui import images, theme, win
from mommyclicker.ui.theme import px

MARGIN = 24
DOT = 12


class PointsOverlay:
    def __init__(self, master):
        self.master = master
        self.window = None

    def show(self, grid) -> None:
        self.hide()
        points = grid.points()
        xs = [x for x, _ in points]
        ys = [y for _, y in points]
        margin = px(MARGIN)
        left, top = min(xs) - margin, min(ys) - margin
        width, height = max(xs) + margin - left, max(ys) + margin - top

        self.window = tk.Toplevel(self.master)
        self.window.configure(bg=theme.KEY)
        self.window.geometry(f"{width}x{height}+{left}+{top}")
        win.make_floating(self.window, theme.KEY)
        win.set_click_through(self.window, True)

        canvas = tk.Canvas(self.window, bg=theme.KEY, highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        line = px(3)
        canvas.create_rectangle(
            line, line, width - line, height - line, outline=theme.YELLOW, width=line
        )
        # Одна картинка точки на все клетки — один элемент холста на точку.
        size = px(DOT)
        dot = images.dot(size, theme.YELLOW, theme.KEY, theme.BG, px(2))
        for x, y in points:
            canvas.create_image(x - left - size // 2, y - top - size // 2, image=dot, anchor="nw")

    def hide(self) -> None:
        if self.window:
            self.window.destroy()
            self.window = None
