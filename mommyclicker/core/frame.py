"""Один кадр RGB и преобразование координат."""

from __future__ import annotations

from dataclasses import dataclass

from mommyclicker.core.spacing import SIDE


@dataclass
class Frame:
    width: int
    height: int
    rgb: bytes
    stride: int

    left: int = 0
    top: int = 0

    def patch(self, first, last):
        x, y = ((a + b - SIDE) // 2 for a, b in zip(first, last))
        x -= self.left
        y -= self.top
        if x < 0 or y < 0 or x + SIDE > self.width or y + SIDE > self.height:
            return None
        rows = (j * self.stride + x * 3 for j in range(y, y + SIDE))
        data = b"".join(self.rgb[i : i + SIDE * 3] for i in rows)
        return bytes((r + 2 * g + b) // 4 for r, g, b in zip(data[::3], data[1::3], data[2::3]))
