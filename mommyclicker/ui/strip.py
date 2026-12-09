"""Свёрнутое окно — полоска 340 × 84: сколько осталось, «Пауза», «Стоп», «Развернуть»."""

from __future__ import annotations

from mommyclicker.ui import theme
from mommyclicker.ui.theme import BG
from mommyclicker.ui.words import plural


def _mini(view, name, x, label, icon, face, hover, fg, action, tip) -> None:
    p = view.p
    if view.is_hover(name):
        face = hover
    p.rrect(x, 11, 58, 62, 14, face, BG)
    p.icon(icon, x + 29, 32, 16, fg, face)
    p.text(x + 29, 55, label, 13, 700, fg, "center")
    view.add_area(name, x, 11, 58, 62, action, tip)


def draw(view, info, on_pause, on_stop, on_expand) -> None:
    """info — тот же bottom_panel.Info."""
    p = view.p
    p.rrect(
        0,
        0,
        theme.WIDTH,
        theme.STRIP_HEIGHT,
        theme.STRIP_RADIUS,
        BG,
        theme.KEY,
        border=theme.BORDER,
        bw=1,
    )

    if info.mode in ("countdown", "running"):
        left = info.total - info.done
        x = 16 + p.text(16, 34, str(left), 30, 800, theme.YELLOW)
        p.text(x + 6, 37, "осталось", 14, 700, theme.TEXT)
        p.text(
            16,
            60,
            f"из {info.total} {plural(info.total, 'клетки', 'клеток', 'клеток')}",
            13,
            600,
            theme.MUTED,
        )
        label, icon = ("Дальше", "play") if info.paused else ("Пауза", "pause")
        _mini(
            view,
            "s_pause",
            158,
            label,
            icon,
            theme.YELLOW,
            theme.YELLOW_HOVER,
            BG,
            on_pause,
            "Пауза (F8)",
        )
        _mini(
            view,
            "s_stop",
            224,
            "Стоп",
            "stop",
            theme.RED,
            theme.RED_HOVER,
            theme.WHITE,
            on_stop,
            "Стоп (Esc)",
        )
    elif info.count:
        x = 16 + p.text(16, 34, str(info.count), 30, 800, theme.YELLOW)
        p.text(x + 6, 37, plural(info.count, "клетка", "клетки", "клеток"), 14, 700, theme.TEXT)
        p.text(16, 60, "готово к сбору · F8", 13, 600, theme.MUTED)
    else:
        p.text(16, 34, "Грядка не выбрана", 17, 700, theme.TEXT)
        p.text(16, 60, "F9 — выбрать грядку", 13, 600, theme.MUTED)

    face = theme.BORDER if view.is_hover("expand") else theme.CARD
    p.rrect(290, 11, 40, 62, 14, face, BG)
    p.icon("chevron", 310, 42, 16, theme.TEXT, face)
    view.add_area("expand", 290, 11, 40, 62, on_expand, "Развернуть окно")
