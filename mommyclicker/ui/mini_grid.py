"""Мини-грядка в шаге 2: точки грядки в маленьком окошке, собранные клетки — зелёные."""

from __future__ import annotations

import tkinter as tk

from mommyclicker.core.geometry import HIVE_SLOPE
from mommyclicker.ui import theme
from mommyclicker.ui.theme import BG, mix, px

W, H = 60, 36  # окошко в пикселях дизайна
PAD = 4


def position(grid, index: int) -> tuple:
    """Где на экране клетка с номером index из Grid.points(): (ряд, столбец) сверху слева."""
    col, row = grid.indices(index)
    col_axis, row_axis = grid.axes
    if col_axis[0] < 0:
        col = grid.cols - 1 - col
    if grid.diamond:
        if row_axis[0] < 0:
            row = grid.rows - 1 - row
        return col + grid.rows - 1 - row, col + row
    if row_axis[1] < 0:
        row = grid.rows - 1 - row
    return row, col


class MiniGrid:
    def __init__(self):
        self.image = None
        self.painted = None  # что уже нарисовано: не перерисовывать при наведении
        self.grid = None
        self.done = 0
        self.colors = ("", "")

    def draw(self, p, x, y, grid, done: int, fade: float) -> None:
        p.rrect(
            x, y, W, H, 8, BG, mix(theme.CARD, BG, fade), border=mix(theme.LINE, BG, fade), bw=1
        )
        w, h = px(W - 2 * PAD), px(H - 2 * PAD)
        if self.image is None or self.image.width() != w or self.image.height() != h:
            self.image = tk.PhotoImage(width=w, height=h)
            self.painted = None
        self.colors = (mix(theme.YELLOW, BG, fade), mix(theme.GREEN, BG, fade))
        key = (grid, done, self.colors)
        if key != self.painted:
            self.grid, self.done = grid, 0
            self.image.put(BG, to=(0, 0, w, h))
            for i in range(grid.count):
                self._cell(i, self.colors[0])
            self.update(done)
            self.painted = key
        p.image(x + PAD, y + PAD, self.image)

    def update(self, done: int) -> None:
        """Во время сбора: докрасить только новые собранные клетки."""
        if self.grid is None or done == self.done:
            return
        if done < self.done:
            for i in range(done, self.done):
                self._cell(i, self.colors[0])
        for i in range(self.done, done):
            self._cell(i, self.colors[1])
        self.done = done
        self.painted = (self.grid, done, self.colors)

    def _cell(self, index: int, color: str) -> None:
        g = self.grid
        w, h = self.image.width(), self.image.height()
        cols, rows = g.cols, g.rows
        if g.diamond:
            cols = rows = g.cols + g.rows - 1
        aspect = HIVE_SLOPE if g.diamond else 1
        step_x = min(w / cols, h / (rows * aspect))
        step_y = step_x * aspect
        size = max(1, round(step_y if step_y < 3 else step_y * 0.6))
        row, col = position(g, index)
        x1 = int((w - cols * step_x) / 2 + col * step_x + (step_x - size) / 2)
        y1 = int((h - rows * step_y) / 2 + row * step_y + (step_y - size) / 2)
        self.image.put(color, to=(x1, y1, x1 + size, y1 + size))
