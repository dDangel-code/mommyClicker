"""Проверка шага на синтетических грядках без снимков игры."""

import random

import pytest

from mommyclicker.core.spacing import SIDE, detect_step


@pytest.mark.parametrize("step,diamond", [(22, True), (38, True), (50, True), (32, False)])
def test_first_repeat_at_different_scales(step, diamond):
    rng = random.Random(42)
    tile = bytes(rng.randrange(256) for _ in range(step * step))

    def pixel(x, y):
        if diamond:
            x += step * (y // (step // 2))
            return tile[(y % (step // 2)) * 2 * step + x % (2 * step)]
        return tile[y % step * step + x % step]

    image = bytes(pixel(x, y) for y in range(SIDE) for x in range(SIDE))
    assert detect_step(image, diamond) == (step, step)


def test_no_guess_on_grass_noise_or_single_stripe():
    rng = random.Random(5)
    assert detect_step(bytes(SIDE * SIDE), True) is None
    assert detect_step(bytes(rng.randrange(256) for _ in range(SIDE * SIDE)), True) is None
    assert detect_step(bytes(x % 24 for x in range(SIDE)) * SIDE, False) is None


def test_cows_have_different_spacing_in_each_direction():
    from mommyclicker.core.geometry import make_grid

    rng = random.Random(12)
    tile = bytes(rng.randrange(256) for _ in range(120 * 60))
    image = bytes(
        tile[(x + 2 * y) % 120 * 60 + (x - 2 * y) % 60] for y in range(SIDE) for x in range(SIDE)
    )
    steps = detect_step(image, True)
    assert steps == (60, 30)
    grid = make_grid((516, 660), (1794, 688), steps, diamond=True)
    assert (grid.cols, grid.rows) == (12, 21)
    assert len(set(grid.points())) == 252
