"""Центры клеток между противоположными углами грядки и обход змейкой."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import cached_property

DEFAULT_STEP = 40
HIVE_STEP_X = 50  # Расстояние по X между соседними ульями на снимке «Запорожья».
HIVE_SLOPE = 0.5
MAX_CELLS_WITHOUT_WARNING = 2000


def _spans(first, last, diamond):
    dx, dy = last[0] - first[0], last[1] - first[1]
    if diamond:
        # По двум направлениям рядов: dx = u + v, dy = (u − v) × наклон.
        return (dx + dy / HIVE_SLOPE) / 2, (dx - dy / HIVE_SLOPE) / 2
    return dx, dy


@dataclass(frozen=True)
class Grid:
    first: tuple[int, int]
    last: tuple[int, int]
    cols: int
    rows: int
    diamond: bool = False
    step: float | tuple[float, float] | None = None

    targets: dict[tuple[int, int], tuple[int, int]] = field(
        default_factory=dict, repr=False, hash=False
    )

    def fraction(self, point):
        a, b = _spans(self.first, self.last, self.diamond)
        c, r = _spans(self.first, point, self.diamond)
        return c / a if a else 0, r / b if b else 0

    def contains(self, point):
        if self.cols <= 1 or self.rows <= 1:
            return False
        return all(0 <= v <= 1 for v in self.fraction(point))

    @property
    def count(self) -> int:
        return self.cols * self.rows

    @cached_property
    def axes(self) -> tuple:
        u, v = _spans(self.first, self.last, self.diamond)
        # Для одного ряда сохраняем обе отметки даже при неточном щелчке.
        dx, dy = self.last[0] - self.first[0], self.last[1] - self.first[1]
        if self.rows == 1:
            return (dx, dy), (0, 0)
        if self.cols == 1:
            return (0, 0), (dx, dy)
        if not self.diamond:
            return (u, 0), (0, v)
        return (u, u * HIVE_SLOPE), (v, -v * HIVE_SLOPE)

    def indices(self, index: int) -> tuple[int, int]:
        row, col = divmod(index, self.cols)
        return (self.cols - 1 - col if row % 2 else col), row

    def _point(self, col: int, row: int) -> tuple[int, int]:
        (cx, cy), (rx, ry) = self.axes
        c = col / (self.cols - 1) if self.cols > 1 else 0
        r = row / (self.rows - 1) if self.rows > 1 else 0
        return round(self.first[0] + cx * c + rx * r), round(self.first[1] + cy * c + ry * r)

    @cached_property
    def bounds(self) -> tuple[int, int, int, int]:
        corners = [self._point(c, r) for c in (0, self.cols - 1) for r in (0, self.rows - 1)]
        xs, ys = zip(*corners)
        return min(xs), min(ys), max(xs), max(ys)

    def points(self) -> list[tuple[int, int]]:
        points = (self._point(*self.indices(i)) for i in range(self.count))
        return [self.targets.get(p, p) for p in points]


def _count_for_step(length: float, step: float) -> int:
    return max(1, round(abs(length) / step) + 1)


def make_grid(
    first: tuple[int, int],
    last: tuple[int, int],
    step: float | tuple[float, float] | None = None,
    *,
    diamond: bool = False,
) -> Grid:
    if step is None:
        step = HIVE_STEP_X if diamond else DEFAULT_STEP
    u, v = _spans(first, last, diamond)
    col_step, row_step = step if isinstance(step, tuple) else (step, step)
    return Grid(
        first, last, _count_for_step(u, col_step), _count_for_step(v, row_step), diamond, step
    )


def change_density(grid: Grid, delta: int) -> Grid:
    """Меняем число клеток по длинной стороне, сохраняя обе отметки."""
    u, v = _spans(grid.first, grid.last, grid.diamond)
    length = max(abs(u), abs(v))
    if length == 0:
        return grid
    intervals = max(1, max(grid.cols, grid.rows) - 1 + delta)
    return make_grid(grid.first, grid.last, length / intervals, diamond=grid.diamond)
