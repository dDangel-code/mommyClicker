"""Шаг 3: выбор скорости сбора."""

from __future__ import annotations

from mommyclicker.ui import buttons, card, theme

PRESETS = {"Медленно": 300, "Обычно": 150, "Быстро": 60}


def preset_name(saved_ms) -> str:
    """Для старой ручной настройки подбираем ближайшую скорость."""
    try:
        ms = int(saved_ms)
    except (TypeError, ValueError, OverflowError):
        return "Обычно"
    return min(PRESETS, key=lambda name: abs(PRESETS[name] - ms))


def draw(view, y, is_open, pause_ms, on_pause, fade=1.0, enabled=True) -> float:
    if not is_open:
        card.draw(view, y, 54, "waiting", 3, "Скорость сбора")
        view.p.text(
            card.X + card.W - card.PAD,
            y + 27,
            preset_name(pause_ms),
            14,
            500,
            theme.FAINT,
            anchor="e",
        )
        return 54

    h = 106
    card.draw(view, y, h, "open", 3, "Скорость сбора", fade=fade)
    bg = theme.mix(theme.CARD, theme.BG, fade)
    for i, (name, ms) in enumerate(PRESETS.items()):
        buttons.flat(
            view,
            f"preset{i}",
            card.X + card.PAD + i * 98,
            y + 50,
            92,
            44,
            name,
            bg,
            lambda ms=ms: on_pause(ms),
            selected=pause_ms == ms,
            tip=f"Скорость сбора — {name.lower()}",
            fade=fade,
            enabled=enabled,
        )
    return h
