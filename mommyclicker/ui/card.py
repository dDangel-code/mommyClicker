"""Карточка шага: фон, кружок с номером или галочкой, заголовок и подпись.

Состояния: waiting (только рамка), active (жёлтая рамка), open (жёлтый номер), done (галочка).
"""

from __future__ import annotations

from mommyclicker.ui import theme
from mommyclicker.ui.theme import BG, mix

X = 14
W = 312
PAD = 12
R = 12
BADGE = 28


def draw(view, y, h, state, number, title, subtitle="", row_h=30, fade=1.0) -> None:
    """row_h — высота верхней строки (30 под кружок, 44 если справа кнопка)."""
    p = view.p
    card = mix(theme.CARD, BG, fade)
    cy = y + PAD + row_h / 2
    bx, by = X + PAD, cy - BADGE / 2

    if state == "waiting":
        p.rrect(X, y, W, h, R, BG, BG, border=theme.LINE, bw=1)
        p.dot(bx, by, BADGE, BG, BG, border=theme.LINE_STRONG, bw=1.5)
        p.text(bx + BADGE / 2, cy, str(number), 14, 600, theme.FAINT, anchor="center")
        p.text(X + 52, cy, title, 16, 600, theme.FAINT)
        return

    if state == "active":
        p.rrect(X, y, W, h, R, card, BG, border=theme.YELLOW, bw=1.5)
    else:
        p.rrect(X, y, W, h, R, card, BG)

    if state == "done":
        green = mix(theme.GREEN, BG, fade)
        p.dot(bx, by, BADGE, green, card)
        p.icon("check", bx + BADGE / 2, cy, 16, mix(theme.GREEN_DARK, BG, fade), green)
    else:
        p.dot(bx, by, BADGE, mix(theme.YELLOW, BG, fade), card)
        p.text(bx + BADGE / 2, cy, str(number), 14, 600, mix(theme.INK, BG, fade), anchor="center")

    if subtitle:
        p.text(X + 52, cy - 10, title, 16, 600, mix(theme.TEXT, BG, fade))
        p.text(X + 52, cy + 10, subtitle, 13, 500, mix(theme.GREEN, BG, fade))
    else:
        p.text(X + 52, cy, title, 16, 600, mix(theme.TEXT, BG, fade))
