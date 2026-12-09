"""Мини-грядка в шаге 2: точки грядки в маленьком окошке, собранные клетки — зелёные."""

from __future__ import annotations

import tkinter as tk

from mommyclicker.ui import theme
from mommyclicker.ui.theme import BG, mix, px

W, H = 60, 36  # окошко в пикселях дизайна
PAD = 4


def position(grid, index: int) -> tuple:
    """Где на экране клетка с номером index из Grid.points(): (ряд, столбец) сверху слева."""
    row, k = divmod(index, grid.cols)
    col = k if row % 2 == 0 else grid.cols - 1 - k
    # Первая клетка может быть справа или снизу.
    if grid.last[0] < grid.first[0]:
        col = grid.cols - 1 - col
    if grid.last[1] < grid.first[1]:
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
        step = min(w / g.cols, h / g.rows)
        if step >= 3:
            step = int(step)  # целый шаг — ровные промежутки между точками
        size = max(1, round(step if step < 3 else step * 0.6))
        row, col = position(g, index)
        x1 = int((w - g.cols * step) / 2 + col * step + (step - size) / 2)
        y1 = int((h - g.rows * step) / 2 + row * step + (step - size) / 2)
        self.image.put(color, to=(x1, y1, x1 + size, y1 + size))
