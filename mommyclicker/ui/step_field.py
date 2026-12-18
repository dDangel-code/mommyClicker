"""Шаг 1: выбор грядки."""

from __future__ import annotations

from mommyclicker.ui import buttons, card
from mommyclicker.ui.theme import CARD

TIP = "Отметить центры двух противоположных угловых клеток"


def draw(view, y, selected, on_select, diamond, on_shape, fade=1.0, enabled=True) -> float:
    """Возвращает высоту карточки."""
    left = card.X + card.PAD
    width = card.W - 2 * card.PAD
    if selected:
        h = 106
        card.draw(view, y, h, "done", 1, "Выбрать заново", fade=fade)
        buttons.flat(
            view,
            "again",
            left,
            y + 51,
            122,
            40,
            "Две точки",
            CARD,
            on_select,
            tip=TIP,
            fade=fade,
            enabled=enabled,
        )
        buttons.flat(
            view,
            "area",
            left + 128,
            y + 51,
            width - 128,
            40,
            "Область",
            CARD,
            lambda: on_select(True),
            tip="Зажмите левую кнопку и тяните мышь",
            fade=fade,
            enabled=enabled,
        )
        return h

    h = 212
    card.draw(view, y, h, "active", 1, "Выберите грядку")
    for i, (label, shape) in enumerate((("Ромбом", True), ("Прямые ряды", False))):
        buttons.flat(
            view,
            f"layout{i}",
            left + i * 147,
            y + 49,
            141,
            38,
            label,
            CARD,
            lambda shape=shape: on_shape(shape),
            selected=shape == diamond,
        )
    buttons.big(
        view,
        "select",
        left,
        y + 97,
        width,
        44,
        "Две точки",
        16,
        "yellow",
        CARD,
        on_select,
        key="F9",
        tip=TIP,
    )
    buttons.big(
        view,
        "area",
        left,
        y + 151,
        width,
        44,
        "Выделить область",
        16,
        "dark",
        CARD,
        lambda: on_select(True),
        tip="Зажмите левую кнопку и тяните мышь",
    )
    return h
