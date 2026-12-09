"""Шаг 1: выбор грядки."""

from __future__ import annotations

from mommyclicker.ui import buttons, card, theme
from mommyclicker.ui.theme import CARD

TIP = "Щёлкнуть по центру первой и последней клетки"


def draw(view, y, grid, on_select, fade=1.0, enabled=True) -> float:
    """Возвращает высоту карточки."""
    p = view.p
    if grid:
        h = 68
        card.draw(view, y, h, "done", 1, "Грядка", f"выбрано {grid.cols} × {grid.rows}", 44, fade)
        buttons.outline(
            view,
            "again",
            card.X + card.W - card.PAD,
            y + 12,
            "Заново",
            "F9",
            theme.mix(CARD, theme.BG, fade),
            on_select,
            tip=TIP,
            fade=fade,
            enabled=enabled,
        )
        return h

    left = card.X + card.PAD
    width = card.W - 2 * card.PAD
    hint = [
        ("Уменьшите масштаб игры до самого мелкого. Потом щёлкните по", 14, 500, theme.MUTED),
        ("первой", 14, 700, theme.TEXT),
        ("и", 14, 500, theme.MUTED),
        ("последней", 14, 700, theme.TEXT),
        ("клетке поля.", 14, 500, theme.MUTED),
    ]
    # Сначала меряем подсказку, чтобы знать высоту карточки, потом рисуем по порядку.
    hint_h = _hint_height(p, hint, width)
    h = card.PAD + 30 + 8 + hint_h + 8 + 52 + 4 + card.PAD
    card.draw(view, y, h, "active", 1, "Выберите грядку")
    p.rich(left, y + 50, width, hint, 19)
    buttons.big(
        view,
        "select",
        left,
        y + 58 + hint_h,
        width,
        52,
        "Выбрать грядку",
        18,
        "yellow",
        CARD,
        on_select,
        r=14,
        lip=4,
        key="F9",
        tip=TIP,
    )
    return h


def _hint_height(p, runs, width) -> float:
    lines, x = 1, 0.0
    for text, size, weight, _ in runs:
        space = p.measure(" ", size, weight)
        for word in text.split():
            w = p.measure(word, size, weight)
            if x + w > width and x > 0:
                lines, x = lines + 1, 0.0
            x += w + space
    return lines * 19
