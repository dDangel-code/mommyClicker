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
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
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


def test_hives_between_left_and_right_marks_form_three_by_three():
    grid = make_grid((127, 140), (326, 140), diamond=True)
    assert (grid.cols, grid.rows) == (3, 3)
    expected = [
        (127, 140),
        (177, 165),
        (227, 190),
        (276, 165),
        (227, 140),
        (177, 115),
        (227, 90),
        (276, 115),
        (326, 140),
    ]
    points = grid.points()
    assert len(set(points)) == 9
    for actual, center in zip(points, expected):
        assert all(abs(a - b) <= 1 for a, b in zip(actual, center))


def test_three_by_four_hives_from_any_opposite_corners():
    centers = {
        (127 + 50 * (col + row), 140 + 25 * (col - row)) for row in range(4) for col in range(3)
    }
    for a, b in [((127, 140), (377, 115)), ((227, 190), (277, 65))]:
        for first, last in [(a, b), (b, a)]:
            grid = make_grid(first, last, diamond=True)
            assert (grid.cols, grid.rows) == (3, 4)
            points = grid.points()
            assert len(points) == 12 and set(points) == centers
            assert points[0] == first
            assert grid.bounds == (127, 65, 377, 190)
            for (x, y), (nx, ny) in zip(points, points[1:]):
                assert (abs(nx - x), abs(ny - y)) == (50, 25)


def test_diamond_density_at_other_zoom_preserves_both_marks():
    grid = change_density(make_grid((0, 0), (300, 0), diamond=True), -1)
    assert (grid.cols, grid.rows) == (3, 3)
    assert grid.bounds == (0, -75, 300, 75)
    assert (150, 0) in grid.points()


def test_single_hive_and_single_slanted_row_with_imprecise_marks():
    assert make_grid((-10, -20), (-10, -20), diamond=True).points() == [(-10, -20)]
    grid = make_grid((0, 0), (100, 51), diamond=True)
    assert (grid.cols, grid.rows) == (3, 1)
    assert grid.points() == [(0, 0), (50, 26), (100, 51)]


def test_almost_straight_row_preserves_second_click():
    grid = make_grid((100, 100), (180, 103), step=40)
    assert grid.points() == [(100, 100), (140, 102), (180, 103)]
