"""Шаг 3: скорость кликов — готовые варианты, точная пауза и одинарный или двойной клик."""

from __future__ import annotations

from mommyclicker.ui import buttons, card, theme
from mommyclicker.ui.words import seconds_text

PRESETS = [("Медленно", 300), ("Обычно", 150), ("Быстро", 60)]
MIN_PAUSE = 30
MAX_PAUSE = 3000


def next_pause(ms: int, direction: int) -> int:
    """Шаг кнопок «−» и «+»: мелкий для коротких пауз, крупнее для длинных."""
    border = ms if direction > 0 else ms - 1
    step = 10 if border < 200 else 50 if border < 1000 else 100
    return max(MIN_PAUSE, min(MAX_PAUSE, ms + direction * step))


def preset_name(ms: int) -> str:
    for name, value in PRESETS:
        if value == ms:
            return name
    return f"{ms} мс"


def draw(view, y, is_open, pause_ms, clicks, on_pause, on_clicks, fade=1.0, enabled=True) -> float:
    """on_pause(ms) и on_clicks(1 | 2) вызываются при выборе."""
    p = view.p
    if not is_open:
        card.draw(view, y, 54, "waiting", 3, "Скорость кликов")
        p.text(
            card.X + card.W - card.PAD,
            y + 27,
            preset_name(pause_ms),
            14,
            500,
            theme.mix(theme.MUTED, theme.BG, 0.5),
            anchor="e",
        )
        return 54

    h = 206
    card.draw(view, y, h, "open", 3, "Скорость кликов", fade=fade)
    bg = theme.mix(theme.CARD, theme.BG, fade)
    text = theme.mix(theme.TEXT, theme.BG, fade)
    left = card.X + card.PAD

    for i, (name, ms) in enumerate(PRESETS):
        buttons.flat(
            view,
            f"preset{i}",
            left + i * 98,
            y + 50,
            92,
            48,
            name,
            bg,
            lambda ms=ms: on_pause(ms),
            selected=pause_ms == ms,
            caption=seconds_text(ms),
            fade=fade,
            enabled=enabled,
        )

    p.text(left, y + 118, "Пауза между", 14, 600, text)
    p.text(left, y + 135, "кликами", 14, 600, text)
    buttons.flat(
        view,
        "minus",
        left + 134,
        y + 106,
        40,
        40,
        "−",
        bg,
        lambda: on_pause(next_pause(pause_ms, -1)),
        size=20,
        tip="Меньше пауза — быстрее сбор",
        fade=fade,
        enabled=enabled,
    )
    p.text(left + 211, y + 126, f"{pause_ms} мс", 18, 800, text, anchor="center")
    buttons.flat(
        view,
        "plus",
        left + 248,
        y + 106,
        40,
        40,
        "+",
        bg,
        lambda: on_pause(next_pause(pause_ms, +1)),
        size=20,
        tip="Больше пауза — если игра не успевает за кликами",
        fade=fade,
        enabled=enabled,
    )

    p.text(left, y + 174, "Нажимать", 14, 600, text)
    buttons.flat(
        view,
        "once",
        left + 160,
        y + 154,
        60,
        40,
        "1 раз",
        bg,
        lambda: on_clicks(1),
        selected=clicks == 1,
        tip="Один щелчок по каждой клетке",
        fade=fade,
        enabled=enabled,
    )
    buttons.flat(
        view,
        "twice",
        left + 226,
        y + 154,
        62,
        40,
        "2 раза",
        bg,
        lambda: on_clicks(2),
        selected=clicks == 2,
        tip="Двойной щелчок — если игра собирает только так",
        fade=fade,
        enabled=enabled,
    )
    return h
