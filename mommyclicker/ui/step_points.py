"""Шаг 2: форма грядки, количество клеток и миниатюра обхода."""

from __future__ import annotations

from mommyclicker.ui import buttons, card, mini_grid, theme
from mommyclicker.ui.words import plural


def draw(
    view, y, grid, mini, done, on_shape, on_sparser, on_denser, fade=1.0, enabled=True
) -> float:
    """mini — MiniGrid, done — сколько клеток уже собрано (зелёные)."""
    if not grid:
        card.draw(view, y, 54, "waiting", 2, "Проверьте грядку")
        return 54

    h = 160
    count = grid.count
    card.draw(
        view,
        y,
        h,
        "done",
        2,
        "Проверьте грядку",
        f"{count} {plural(count, 'клетка', 'клетки', 'клеток')}",
        40,
        fade,
    )
    mini.draw(view.p, card.X + card.W - card.PAD - mini_grid.W, y + 14, grid, done, fade)
    bg = theme.mix(theme.CARD, theme.BG, fade)
    left = card.X + card.PAD
    for i, (label, diamond) in enumerate((("Ромбом", True), ("Прямые ряды", False))):
        buttons.flat(
            view,
            f"shape{i}",
            left + i * 147,
            y + 60,
            141,
            40,
            label,
            bg,
            lambda diamond=diamond: on_shape(diamond),
            selected=grid.diamond == diamond,
            tip="Ряды идут по диагонали" if diamond else "Ряды идут по горизонтали",
            fade=fade,
            enabled=enabled,
        )
    buttons.flat(
        view,
        "sparser",
        left,
        y + 108,
        141,
        40,
        "− Меньше клеток",
        bg,
        on_sparser,
        tip="Уменьшить число клеток в грядке",
        fade=fade,
        enabled=enabled,
    )
    buttons.flat(
        view,
        "denser",
        left + 147,
        y + 108,
        141,
        40,
        "+ Больше клеток",
        bg,
        on_denser,
        tip="Увеличить число клеток в грядке",
        fade=fade,
        enabled=enabled,
    )
    return h
