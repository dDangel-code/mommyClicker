"""Шаг 2: форма грядки, количество клеток и миниатюра обхода."""

from __future__ import annotations

from mommyclicker.ui import buttons, card, mini_grid, theme


def draw(view, y, field, grid, diamond, mini, done, on_shape, approximate, fade=1.0, enabled=True):
    if not field:
        card.draw(view, y, 54, "waiting", 2, "Расположение клеток")
        return 54

    h = 114
    label = "Примерный шаг" if approximate else "Шаг определён"
    if grid.targets:
        label = "По значкам и рядам" if not approximate else "Значки и оценка"
    card.draw(view, y, h, "done", 2, "Участок выбран", label, 40, fade)
    mini.draw(view.p, card.X + card.W - card.PAD - mini_grid.W, y + 14, grid, done, fade)
    bg = theme.mix(theme.CARD, theme.BG, fade)
    left = card.X + card.PAD
    for i, (label, shape) in enumerate((("Ромбом", True), ("Прямые ряды", False))):
        buttons.flat(
            view,
            f"shape{i}",
            left + i * 147,
            y + 60,
            141,
            40,
            label,
            bg,
            lambda shape=shape: on_shape(shape),
            selected=shape == diamond,
            tip="Ряды идут по диагонали" if shape else "Ряды идут по горизонтали",
            fade=fade,
            enabled=enabled,
        )
    return h
