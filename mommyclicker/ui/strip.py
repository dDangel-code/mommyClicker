"""Свёрнутое окно — полоска 340 × 84: значок, сколько собрано, «Пауза», «Стоп», «Окно»."""

from __future__ import annotations

import tkinter as tk

from mommyclicker.paths import ASSETS
from mommyclicker.ui import buttons, theme
from mommyclicker.ui.select_overlay import PROMPTS
from mommyclicker.ui.theme import BG
from mommyclicker.ui.words import duration, plural

_logo = None


def _logo_image() -> tk.PhotoImage:
    global _logo
    if _logo is None:
        name = f"logo-{round(theme.scale * 100)}.png"
        _logo = tk.PhotoImage(file=str(ASSETS / "img" / name))
    return _logo


def _mini(view, name, x, w, label, icon, style, action, tip) -> None:
    """Кнопка 56 высотой: значок и слово под ним."""
    p = view.p
    face, hover, fg, border = buttons.STYLES[style]
    if view.is_hover(name):
        face = hover
    p.rrect(x, 14, w, 56, 8, face, BG, border=border, bw=1)
    p.icon(icon, x + w / 2, 33, 14, fg, face)
    p.text(x + w / 2, 55, label, 12, 500, fg, "center")
    view.add_area(name, x, 14, w, 56, action, tip)


def _title(p, number, after: str) -> None:
    x = 60 + p.text(60, 32, str(number), 18, 700, theme.YELLOW)
    p.text(x + 4, 33, after, 13, 500, theme.TEXT)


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
        border=theme.LINE,
        bw=1,
    )
    p.image(12, 22, _logo_image())

    if info.mode in ("countdown", "running"):
        if info.mode == "countdown":
            _title(p, info.seconds, "до старта")
            sub = "уберите руку с мышки"
        else:
            _title(p, info.done, f"из {info.total}")
            sub = "на паузе" if info.paused else f"клики · ≈ {duration(info.seconds)}"
        p.text(60, 55, sub, 13, 500, theme.MUTED)
        label, icon = ("Дальше", "play") if info.paused else ("Пауза", "pause")
        _mini(view, "s_pause", 170, 52, label, icon, "yellow", on_pause, "Пауза и продолжение (F8)")
        _mini(view, "s_stop", 226, 52, "Стоп", "stop", "red", on_stop, "Остановить сбор (Esc)")
    elif info.mode == "finished":
        _title(p, info.done, f"из {info.total}")
        p.text(60, 55, info.reason or "готово", 13, 500, theme.MUTED)
    elif info.mode == "marked":
        p.text(60, 32, "Уже нажато", 15, 600, theme.TEXT)
        p.text(60, 55, "F9 — новый участок", 13, 500, theme.MUTED)
    elif info.count:
        _title(p, info.count, plural(info.count, "клетка", "клетки", "клеток"))
        p.text(60, 55, "готово к сбору · F8", 13, 500, theme.MUTED)
    else:
        p.text(60, 32, "Грядка не выбрана", 15, 600, theme.TEXT)
        p.text(60, 55, "F9 — выбрать грядку", 13, 500, theme.MUTED)

    _mini(view, "expand", 282, 46, "Окно", "chevron", "dark", on_expand, "Развернуть окно")


def draw_selection(view, first_set, drawing):
    p = view.p
    p.rect(0, 0, theme.WIDTH, theme.STRIP_HEIGHT, BG)
    prompt = "Зажмите кнопку и тяните мышь" if drawing else PROMPTS[int(first_set)]
    p.text(16, 26, prompt, 15, 600, theme.YELLOW)
    p.text(16, 56, "Правый клик или Esc — отмена", 14, 500, theme.TEXT)
