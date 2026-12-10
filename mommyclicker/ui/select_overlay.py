"""Выбор грядки: монитор затемняется, игрок щёлкает по первой и последней клетке.

Три окна: полупрозрачное затемнение, непрозрачная подсказка сверху и метка первой точки.
Живут только на время выбора. Правый клик или Esc — отмена.
"""

from __future__ import annotations

import tkinter as tk

from mommyclicker.core import mouse
from mommyclicker.ui import images, theme, win
from mommyclicker.ui.painter import Painter
from mommyclicker.ui.theme import px

PROMPTS = [
    "Щёлкните по клетке в углу грядки",
    "Теперь по клетке в противоположном углу",
]
DIM = 0.45
MARK = 22


class SelectOverlay:
    def __init__(self, master, on_selected, on_cancel):
        self.master = master
        self.on_selected = on_selected
        self.on_cancel = on_cancel
        self.first = None
        self.windows = []

        x, y = mouse.cursor_pos()
        left, top, right, bottom = win.monitor_rect(x, y)

        self.dim = self._window(right - left, bottom - top, left, top, "#000000")
        self.dim.attributes("-alpha", DIM)
        dim_canvas = tk.Canvas(self.dim, bg="#000000", highlightthickness=0, cursor="crosshair")
        dim_canvas.pack(fill="both", expand=True)
        self._bind(dim_canvas)

        self.prompt_width = px(560)
        self.prompt = self._window(
            self.prompt_width, px(80), left + (right - left - self.prompt_width) // 2, top + px(48)
        )
        self.prompt_canvas = tk.Canvas(self.prompt, bg=theme.KEY, highlightthickness=0)
        self.prompt_canvas.pack(fill="both", expand=True)
        self._bind(self.prompt_canvas)
        self._draw_prompt()

    def _window(self, w, h, x, y, color=theme.KEY) -> tk.Toplevel:
        window = tk.Toplevel(self.master)
        window.configure(bg=color)
        window.geometry(f"{w}x{h}+{x}+{y}")
        win.make_floating(window, theme.KEY if color == theme.KEY else "")
        self.windows.append(window)
        return window

    def _bind(self, widget) -> None:
        widget.bind("<ButtonPress-1>", self._click)
        widget.bind("<ButtonPress-3>", lambda e: self.cancel())

    def _draw_prompt(self) -> None:
        canvas = self.prompt_canvas
        canvas.delete("all")
        p = Painter(canvas)
        w = self.prompt_width / theme.scale
        p.rrect(0, 0, w, 80, 18, theme.BG, theme.KEY)
        p.text(w / 2, 30, PROMPTS[0 if self.first is None else 1], 22, 600, theme.YELLOW, "center")
        p.text(w / 2, 62, "Правый клик или Esc — отмена", 15, 500, theme.MUTED, "center")

    def _click(self, event) -> None:
        # Точку берём у Windows: она сразу в физических пикселях экрана.
        point = mouse.cursor_pos()
        if self.first is None:
            self.first = point
            self._show_mark(point)
            self._draw_prompt()
        else:
            self.close()
            self.on_selected(self.first, point)

    def _show_mark(self, point) -> None:
        size = px(MARK)
        mark = self._window(size, size, point[0] - size // 2, point[1] - size // 2)
        canvas = tk.Canvas(mark, bg=theme.KEY, highlightthickness=0, cursor="crosshair")
        canvas.pack(fill="both", expand=True)
        image = images.dot(size, theme.YELLOW, theme.KEY, theme.BG, px(3))
        canvas.create_image(0, 0, image=image, anchor="nw")
        self._bind(canvas)

    def cancel(self) -> None:
        self.close()
        self.on_cancel()

    def close(self) -> None:
        for window in self.windows:
            window.destroy()
        self.windows = []
