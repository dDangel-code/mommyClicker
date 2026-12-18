"""Проверки одного прохода по указателям и растениям без них."""

import random

import pytest

from mommyclicker.core.frame import Frame
from mommyclicker.core.geometry import make_grid
from mommyclicker.core.harvest import plan
from mommyclicker.core.markers import marker_step, pointers


def arrows(points):
    width = 216
    stride = width * 3 + 4
    rgb = bytearray(stride * 200)
    for x, y in points:
        for dy in range(10):
            for dx in range(-6 + dy // 2, 6 - dy // 2):
                k = (y + dy) * stride + (x + dx) * 3
                rgb[k : k + 3] = bytes((255, 235, 180) if dx in (1, 2) else (245, 190, 20))
    return Frame(width, 200, bytes(rgb), stride)


def test_one_tip_per_arrow_with_stride_and_window_offset():
    frame = arrows([(60, 60), (100, 80)])
    frame.left, frame.top = -100, 25
    hits = pointers(frame, (-100, 25, 100, 200))
    assert len(hits) == 2
    assert (-40, 96) in hits and (0, 116) in hits


def test_unmarked_cells_stay_in_route_and_outside_arrow_is_ignored():
    coords = [(x, y) for x in range(34, 180, 30) for y in range(29, 160, 30)]
    coords.remove((94, 89))
    frame = arrows(coords + [(198, 50)])
    grid, approximate = plan(frame, (30, 40), (180, 160), False)
    assert not approximate and grid.step == (30, 30)
    assert (94, 70) in grid.points()
    assert (90, 100) in grid.points()
    assert len(set(grid.points())) == grid.count == 30
    assert all(grid.contains(p) for p in grid.points())


def test_dense_diamond_recovers_from_missing_arrows():
    grid = make_grid((192, 531), (1731, 340), 22.5, diamond=True)
    hits = [p for i, p in enumerate(grid.points()) if i % 5 and i % 7]
    assert marker_step(hits, True) == pytest.approx((22.5, 22.5), abs=0.5)
    assert marker_step(hits[:3], True) is None


def test_no_marker_plants_with_empty_centre():
    rng = random.Random(12)
    tile = bytes(rng.randrange(180) for _ in range(24 * 24))
    data = bytearray()
    for y in range(580):
        for x in range(580):
            level = 50 if 175 < x < 405 and 175 < y < 405 else tile[x % 24 * 24 + y % 24]
            data.extend((0, level, 0))
    frame = Frame(580, 580, bytes(data), 580 * 3)
    grid, approximate = plan(frame, (50, 50), (530, 530), False)
    assert not approximate and grid.step == (24, 24)
    assert not grid.targets
    assert grid.count == 441


def test_reversed_diamond_keeps_marked_ends_and_clips_to_slopes():
    area = make_grid((180, 90), (20, 90), 20, diamond=True)
    assert area.contains((100, 55)) and not area.contains((165, 55))
    grid, _ = plan(arrows([(100, 44), (165, 44), (100, 82)]), area.first, area.last, True)
    assert grid.first in grid.points() and grid.last in grid.points()
    assert all(area.contains(point) for point in grid.points())
    assert (165, 55) not in grid.points()
