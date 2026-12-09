"""Сетка клеток между первой и последней клеткой и порядок обхода «змейкой»."""

from __future__ import annotations

from dataclasses import dataclass

# Шаг клетки по умолчанию, пока нет профиля игры и автоподбора (физические пиксели).
DEFAULT_STEP = 40
MAX_CELLS_WITHOUT_WARNING = 2000


@dataclass(frozen=True)
class Grid:
    first: tuple[int, int]  # центр первой клетки
    last: tuple[int, int]  # центр последней клетки
    cols: int
    rows: int

    @property
    def count(self) -> int:
        return self.cols * self.rows

    def points(self) -> list[tuple[int, int]]:
        """Центры клеток змейкой: первый ряд туда, второй обратно и так далее."""
        x1, y1 = self.first
        x2, y2 = self.last
        result = []
        for row in range(self.rows):
            y = _between(y1, y2, row, self.rows)
            cols = range(self.cols) if row % 2 == 0 else reversed(range(self.cols))
            for col in cols:
                result.append((_between(x1, x2, col, self.cols), y))
        return result


def _between(a: int, b: int, index: int, count: int) -> int:
    if count == 1:
        return a
    return round(a + (b - a) * index / (count - 1))


def _count_for_step(length: int, step: float) -> int:
    return max(1, round(abs(length) / step) + 1)


def make_grid(first: tuple[int, int], last: tuple[int, int], step: float = DEFAULT_STEP) -> Grid:
    """Сетка с примерно квадратными клетками заданного шага."""
    dx = last[0] - first[0]
    dy = last[1] - first[1]
    return Grid(first, last, _count_for_step(dx, step), _count_for_step(dy, step))


def change_density(grid: Grid, delta: int) -> Grid:
    """«Чаще» (+1) / «Реже» (−1) по длинной стороне; короткая — под тот же шаг."""
    dx = abs(grid.last[0] - grid.first[0])
    dy = abs(grid.last[1] - grid.first[1])
    if dx == 0 and dy == 0:
        return grid

    if dx >= dy:
        cols = max(2, grid.cols + delta)
        step = dx / (cols - 1)
        rows = _count_for_step(dy, step)
    else:
        rows = max(2, grid.rows + delta)
        step = dy / (rows - 1)
        cols = _count_for_step(dx, step)
    return Grid(grid.first, grid.last, cols, rows)
