from mommyclicker.core.geometry import Grid, make_grid
from mommyclicker.ui.mini_grid import position


def screen_cells(grid):
    """(ряд, столбец) каждой точки обхода по её экранным координатам."""
    xs = sorted({x for x, _ in grid.points()})
    ys = sorted({y for _, y in grid.points()})
    return [(ys.index(y), xs.index(x)) for x, y in grid.points()]


def test_position_matches_points_order():
    for first, last in [((0, 0), (110, 70)), ((110, 70), (0, 0)), ((110, 0), (0, 70))]:
        grid = Grid(first, last, 12, 8)
        assert [position(grid, i) for i in range(grid.count)] == screen_cells(grid)


def test_hive_preview_follows_actual_clicks():
    for start, end in [((0, 0), (250, -25)), ((250, -25), (0, 0)), ((100, 50), (150, -75))]:
        grid = make_grid(start, end, diamond=True)
        assert [position(grid, i) for i in range(grid.count)] == screen_cells(grid)
