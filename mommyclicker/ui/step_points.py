"""Шаг 2: проверка точек и кнопки «Реже» / «Чаще»."""

from __future__ import annotations

from mommyclicker.ui import buttons, card, mini_grid, theme
from mommyclicker.ui.words import plural


def draw(view, y, grid, mini, done, on_sparser, on_denser, fade=1.0, enabled=True) -> float:
    """mini — MiniGrid, done — сколько клеток уже собрано (зелёные)."""
    if not grid:
        card.draw(view, y, 54, "waiting", 2, "Проверьте точки")
        return 54

    h = 112
    count = grid.count
    card.draw(
        view,
        y,
        h,
        "done",
        2,
        "Точки на месте?",
        f"{count} {plural(count, 'точка', 'точки', 'точек')}",
        40,
        fade,
    )
    mini.draw(view.p, card.X + card.W - card.PAD - mini_grid.W, y + 14, grid, done, fade)
    bg = theme.mix(theme.CARD, theme.BG, fade)
    left = card.X + card.PAD
    buttons.flat(
        view,
        "sparser",
        left,
        y + 60,
        141,
        40,
        "− Реже точки",
        bg,
        on_sparser,
        tip="Если точки стоят между растениями",
        fade=fade,
        enabled=enabled,
    )
    buttons.flat(
        view,
        "denser",
        left + 147,
        y + 60,
        141,
        40,
        "+ Чаще точки",
        bg,
        on_denser,
        tip="Если у некоторых растений нет точки",
        fade=fade,
        enabled=enabled,
    )
    return h
