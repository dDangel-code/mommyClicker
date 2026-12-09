from mommyclicker.ui.images import circle, polygon, segment


def test_polygon_inside_is_negative_for_both_point_orders():
    for points in ([(0, 0), (10, 0), (10, 10), (0, 10)], [(0, 0), (0, 10), (10, 10), (10, 0)]):
        shape = polygon(points)
        assert shape(5, 5) < 0
        assert shape(-1, 5) > 0
        assert shape(5, 12) > 0


def test_circle_and_segment():
    assert circle(5, 5, 3)(5, 5) < 0
    assert circle(5, 5, 3)(9, 5) > 0
    line = segment(0, 0, 10, 0, 1)
    assert line(5, 0.5) < 0
    assert line(5, 2) > 0
