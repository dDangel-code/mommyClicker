"""Размещение полоски управления между кликами по видимым клеткам."""

from threading import Event


def placements(points, frame, screen, strip, margin):
    w, h = screen
    sw, sh = strip
    corners = [(x, y) for x in (w - sw - margin, margin) for y in (4 * margin, h - sh - margin)]

    def covered(corner, point):
        x, y = corner
        a, b = point
        return (
            x - 6 <= a * w / frame.width <= x + sw + 6
            and y - 6 <= b * h / frame.height <= y + sh + 6
        )

    # Подбираем угол с минимумом пересечений, для сплошного поля переносим полоску.
    start = min(corners, key=lambda corner: sum(covered(corner, p) for p in points))
    current = start
    moves = {}
    for point in points:
        if covered(current, point):
            current = next(c for c in corners if not covered(c, point))
            moves[point] = current
    return start, moves


class StripMoves:
    def __init__(self, root, moves):
        self.root = root
        self.moves = moves

    def before_click(self, point):
        if point not in self.moves:
            return
        ready = Event()
        x, y = self.moves[point]

        def relocate():
            self.root.geometry(f"+{x}+{y}")
            self.root.after(70, ready.set)

        self.root.after(0, relocate)
        if not ready.wait(2):
            raise RuntimeError("Не удалось переместить полоску управления")
