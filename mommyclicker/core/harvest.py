"""Один маршрут по указателям и повторяющимся рядам без указателей."""

from __future__ import annotations

import logging
from collections import Counter
from dataclasses import replace

from mommyclicker.core.geometry import make_grid
from mommyclicker.core.markers import marker_step, pointers
from mommyclicker.core.spacing import detect_step


def texture_step(frame, area):
    votes = Counter()
    seen = set()
    for col, row in (
        (0.5, 0.5),
        (0.2, 0.2),
        (0.8, 0.8),
        (0.2, 0.8),
        (0.8, 0.2),
        (0.5, 0.2),
        (0.5, 0.8),
        (0.2, 0.5),
        (0.8, 0.5),
    ):
        point = area._point(col * (area.cols - 1), row * (area.rows - 1))
        if any(abs(point[0] - x) < 32 and abs(point[1] - y) < 32 for x, y in seen):
            continue
        seen.add(point)
        patch = frame.patch(point, point)
        step = detect_step(patch, area.diamond) if patch else None
        if step:
            votes[step] += 1
            if votes[step] >= 3:
                return step
    return votes.most_common(1)[0][0] if votes else None


def _targets(grid, hits):
    # Если два указателя попали в одну клетку, проверяем свободную соседнюю.
    candidates = []
    for hit in hits:
        c, r = grid.fraction(hit)
        c, r = c * (grid.cols - 1), r * (grid.rows - 1)
        for col in range(max(0, round(c) - 1), min(grid.cols, round(c) + 2)):
            for row in range(max(0, round(r) - 1), min(grid.rows, round(r) + 2)):
                distance = (col - c) ** 2 + (row - r) ** 2
                if distance <= 0.8:
                    candidates.append((distance, grid._point(col, row), hit))
    assigned = {}
    used = set()
    for _, point, hit in sorted(candidates):
        if hit in used or point in assigned:
            continue
        used.add(hit)
        if point not in (grid.first, grid.last):
            assigned[point] = hit
    return assigned


def plan(frame, first, last, diamond):
    area = make_grid(first, last, 1, diamond=diamond)
    if frame is None or first == last:
        return make_grid(first, last, diamond=diamond), first != last
    hits = [p for p in pointers(frame, area.bounds) if area.contains(p)]
    texture = texture_step(frame, area)
    markers = marker_step(hits, diamond)
    step = texture or markers
    if texture and markers and all(abs(a - b) <= 2 for a, b in zip(texture, markers)):
        step = markers
    grid = make_grid(first, last, step, diamond=diamond)
    if grid.cols > 1 and grid.rows > 1:
        grid = replace(grid, targets=_targets(grid, hits))
    logging.info(
        "Ряды %s, указатели %s, уточнено %d из %d", texture, markers, len(grid.targets), grid.count
    )
    return grid, step is None
