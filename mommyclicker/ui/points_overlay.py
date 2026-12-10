"""Отладочный предпросмотр точек перед сбором."""

from __future__ import annotations

import tkinter as tk

from mommyclicker.ui import images, theme, win
from mommyclicker.ui.theme import px

MARGIN = 24
DOT = 12


class PointsOverlay:
    def __init__(self, master, *, enabled: bool = False):
        self.master = master
        self.enabled = enabled
        self.window = None

    def show(self, grid) -> None:
        self.hide()
        if not self.enabled:
            return
        x1, y1, x2, y2 = grid.bounds
        margin = px(MARGIN)
        left, top = x1 - margin, y1 - margin
        width, height = x2 + margin - left, y2 + margin - top

        self.window = tk.Toplevel(self.master)
        self.window.configure(bg=theme.KEY)
        self.window.geometry(f"{width}x{height}+{left}+{top}")
        win.make_floating(self.window, theme.KEY)
        win.set_click_through(self.window, True)

        canvas = tk.Canvas(self.window, bg=theme.KEY, highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        # Одна картинка точки на все клетки — один элемент холста на точку.
        size = px(DOT)
        dot = images.dot(size, theme.YELLOW, theme.KEY, theme.BG, px(2))
        for x, y in grid.points():
            canvas.create_image(x - left - size // 2, y - top - size // 2, image=dot, anchor="nw")

    def hide(self) -> None:
        if self.window:
            self.window.destroy()
            self.window = None
