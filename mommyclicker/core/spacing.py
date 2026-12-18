"""Шаг повторяющихся клеток на небольшом снимке середины участка."""

from __future__ import annotations

from statistics import median

MAX_STEP = 80
SIDE = 2 * MAX_STEP + 64


def _period(pixels, samples, diamond, direction):
    errors = {}
    for step in range(8, MAX_STEP + 1):
        if diamond:
            offset = step + direction * round(step / 2) * SIDE
        else:
            offset = step if direction == 1 else step * SIDE
        errors[step] = sum(abs(pixels[i] - pixels[i + offset]) for i in samples) + sum(
            abs(pixels[i] - pixels[i - offset]) for i in samples
        )

    baseline = median(errors.values())
    if baseline < len(samples) * 10:
        return None
    # У повторов через две или три клетки тоже есть минимумы.
    limit = min(0.65 * baseline, min(errors.values()) + 0.18 * baseline)
    for step, error in errors.items():
        if error > limit:
            continue
        if error == min(errors[k] for k in range(max(8, step - 3), min(MAX_STEP, step + 3) + 1)):
            return step
    return None


def detect_step(pixels: bytes, diamond: bool) -> tuple[int, int] | None:
    """У прямоугольных объектов расстояния по двум осям различаются."""
    coords = range(MAX_STEP, SIDE - MAX_STEP, 3)
    samples = [y * SIDE + x for y in coords for x in coords]
    a = _period(pixels, samples, diamond, 1)
    b = _period(pixels, samples, diamond, -1)
    if a is None or b is None:
        return None
    return a, b
