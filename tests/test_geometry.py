from mommyclicker.core.geometry import Grid, change_density, make_grid


def test_snake_order_3x2():
    grid = Grid((0, 0), (20, 10), cols=3, rows=2)
    assert grid.points() == [(0, 0), (10, 0), (20, 0), (20, 10), (10, 10), (0, 10)]


def test_10x10_without_gaps_and_duplicates():
    grid = Grid((100, 200), (460, 560), cols=10, rows=10)
    points = grid.points()
    assert len(points) == 100
    assert len(set(points)) == 100
    assert points[0] == (100, 200)
    assert (460, 560) in points


def test_neighbours_in_snake_are_one_step_apart():
    grid = Grid((0, 0), (90, 90), cols=10, rows=10)
    points = grid.points()
    for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
        assert abs(x1 - x2) + abs(y1 - y2) == 10


def test_last_point_can_be_left_of_first():
    grid = Grid((100, 0), (0, 0), cols=3, rows=1)
    assert grid.points() == [(100, 0), (50, 0), (0, 0)]


def test_single_click_point():
    grid = make_grid((50, 50), (50, 50))
    assert grid.count == 1
    assert grid.points() == [(50, 50)]


def test_make_grid_uses_step():
    grid = make_grid((0, 0), (400, 200), step=40)
    assert (grid.cols, grid.rows) == (11, 6)


def test_density_changes_long_side_by_one():
    grid = make_grid((0, 0), (400, 200), step=40)
    denser = change_density(grid, +1)
    sparser = change_density(grid, -1)
    assert denser.cols == 12
    assert sparser.cols == 10
    assert sparser.rows == 5


def test_density_never_below_two_on_long_side():
    grid = Grid((0, 0), (100, 0), cols=2, rows=1)
    assert change_density(grid, -1).cols == 2


def test_density_vertical_field():
    grid = make_grid((0, 0), (0, 300), step=50)
    assert (grid.cols, grid.rows) == (1, 7)
    assert change_density(grid, +1).rows == 8
