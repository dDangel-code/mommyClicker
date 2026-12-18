"""Жёлтые указатели с бликом справа и сужением к нижнему концу."""

from __future__ import annotations

import re
from collections import Counter, defaultdict

from mommyclicker.core.spacing import MAX_STEP

RED = bytes(int(i >= 215) for i in range(256))
GREEN = bytes(int(i >= 148) for i in range(256))
RUN = re.compile(b"\x01{6,}")


def _triangle(data, mask, width, i, size):
    # За широкой частью у стрелки с обеих сторон тёмная окантовка.
    mid = i + size // 2
    low = mid + round(size * 0.48) * width
    side = round(size * 0.43)
    if not mask[low] or mask[low - side] or mask[low + side]:
        return False
    if mask[mid + size * width]:
        return False
    gold = white = 0
    for row in (mid, mid + round(size * 0.27) * width, low):
        for dx in (-size // 6, 0, round(size * 0.17), round(size * 0.3)):
            k = 3 * (row + dx)
            r, g, b = data[k : k + 3]
            gold += r > 210 and g > 140 and b < 100
            white += r > 215 and g > 185 and b > 105
    return gold >= 4 and white >= 1


def pointers(frame, bounds):
    x1, y1, x2, y2 = bounds
    x1, x2 = x1 - frame.left, x2 - frame.left
    y1, y2 = y1 - frame.top, y2 - frame.top
    x1, y1 = max(x1 - 24, 0), max(y1 - 58, 0)
    x2, y2 = min(x2 + 25, frame.width), min(y2 + 10, frame.height)
    width = x2 - x1
    if width <= 0 or y2 <= y1:
        return []
    data = b"".join(
        frame.rgb[j : j + width * 3]
        for j in range(y1 * frame.stride + x1 * 3, y2 * frame.stride + x1 * 3, frame.stride)
    )
    red = int.from_bytes(data[::3].translate(RED), "little")
    green = int.from_bytes(data[1::3].translate(GREEN), "little")
    mask = (red & green).to_bytes(len(data) // 3, "little")
    hits = []
    for m in RUN.finditer(mask):
        i = m.start()
        size = m.end() - i
        if size > 36 or i + size * width + size >= len(mask) or i % width + size >= width:
            continue
        if _triangle(data, mask, width, i, size):
            hits.append((x1 + i % width + size // 2, y1 + i // width + round(size * 0.9), size))
    return [(x + frame.left, y + frame.top) for x, y in _unique(hits)]


def _unique(hits):
    # Несколько горизонтальных срезов одной стрелки дают один клик.
    occupied = set()
    for x, y, _size in sorted(hits, key=lambda item: -item[2]):
        key = x // 4, y // 4
        if key in occupied:
            continue
        yield x, y
        a, b = key
        occupied.update((a + i, b + j) for i in range(-1, 2) for j in range(-1, 2))


def _distance(lines):
    # Считаем повторы рядом с одной линией, включая пропущенные указатели.
    groups = defaultdict(list)
    votes = Counter()
    for pos, line in sorted(lines):
        key = line // 6
        for k in (key - 1, key, key + 1):
            for prev, other in reversed(groups[k]):
                delta = pos - prev
                if delta > MAX_STEP:
                    break
                if delta >= 8 and abs(line - other) <= 5:
                    votes[delta] += 1
        groups[key].append((pos, line))
    if not votes:
        return None
    peaks = {n: sum(votes[i] for i in range(n - 2, n + 3)) for n in votes}
    threshold = max(5, max(peaks.values()) * 0.72)
    candidates = [
        n for n in peaks if peaks[n] >= threshold and votes[n] >= max(votes[n - 1], votes[n + 1])
    ]
    if not candidates:
        return None
    peak = min(candidates)
    return sum(i * votes[i] for i in range(peak - 2, peak + 3)) / peaks[peak]


def marker_step(hits, diamond):
    if diamond:
        a = _distance((x, x - 2 * y) for x, y in hits)
        b = _distance((x, x + 2 * y) for x, y in hits)
    else:
        a = _distance(hits)
        b = _distance((y, x) for x, y in hits)
    return (a, b) if a and b else None
