"""Карточка шага: фон, кружок с номером или галочкой, заголовок и подпись.

Состояния: waiting (бледная), active (жёлтая рамка), open (жёлтый номер), done (галочка).
"""

from __future__ import annotations

from mommyclicker.ui import theme
from mommyclicker.ui.theme import BG, mix

X = 14
W = 312
PAD = 12


def draw(view, y, h, state, number, title, subtitle="", row_h=30, fade=1.0) -> None:
    """row_h — высота верхней строки (30 под кружок, 44 если справа кнопка)."""
    p = view.p
    if state == "waiting":
        fade = 0.5
    card = mix(theme.CARD, BG, fade)
    if state == "active":
        p.rrect(X, y, W, h, 18, card, BG, border=theme.YELLOW, bw=2)
    else:
        p.rrect(X, y, W, h, 18, card, BG)

    badge = {"active": theme.YELLOW, "open": theme.YELLOW, "done": theme.GREEN}
    cy = y + PAD + row_h / 2
    p.dot(X + PAD, cy - 15, 30, mix(badge.get(state, theme.BORDER), BG, fade), card)
    if state == "done":
        p.icon(
            "check",
            X + PAD + 15,
            cy,
            18,
            mix(theme.GREEN_DARK, BG, fade),
            mix(theme.GREEN, BG, fade),
        )
    else:
        color = theme.MUTED if state == "waiting" else BG
        p.text(X + PAD + 15, cy, str(number), 16, 800, mix(color, BG, fade), anchor="center")

    if subtitle:
        p.text(X + 52, cy - 10, title, 17, 700, mix(theme.TEXT, BG, fade))
        p.text(X + 52, cy + 10, subtitle, 14, 600, mix(theme.GREEN, BG, fade))
    else:
        p.text(X + 52, cy, title, 17, 700, mix(theme.TEXT, BG, fade))
