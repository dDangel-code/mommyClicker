"""Кнопки из дизайна, нарисованные на холсте. fade — яркость (0.4, когда шаги затемнены)."""

from __future__ import annotations

from mommyclicker.ui import theme
from mommyclicker.ui.theme import BG, mix

STYLES = {
    # лицо, при наведении, текст, рамка
    "yellow": (theme.YELLOW, theme.YELLOW_HOVER, theme.INK, ""),
    "red": (theme.RED, theme.RED_HOVER, theme.WHITE, ""),
    "dark": (BG, theme.RAISED, theme.TEXT, theme.LINE),
}


def key_badge(view, x, cy, key: str, bg: str, fill=theme.INK, color=theme.KEYCAP) -> float:
    """Плашка клавиши «F8». Возвращает ширину."""
    w = view.p.measure(key, 12, 500) + 10
    view.p.rrect(x, cy - 9, w, 18, 4, fill, bg)
    view.p.text(x + 5, cy, key, 12, 500, color)
    return w


def big(
    view,
    name,
    x,
    y,
    w,
    h,
    label,
    size,
    style,
    bg,
    action,
    *,
    icon="",
    key="",
    caption="",
    tip="",
    enabled=True,
) -> None:
    """Большая кнопка: «Начать сбор [F8]», «Пауза / клавиша F8»."""
    p = view.p
    if enabled:
        face, hover, fg, border = STYLES[style]
        if view.is_hover(name):
            face = hover
        p.rrect(x, y, w, h, 10, face, bg, border=border, bw=1)
        view.add_area(name, x, y, w, h, action, tip)
    else:
        face, fg = theme.RAISED, theme.FAINT
        p.rrect(x, y, w, h, 10, face, bg)
        key = ""  # на неактивной кнопке клавишу не показываем

    icon_size = size - 3
    icon_w = icon_size + 8 if icon else 0
    label_w = p.measure(label, size, 600)
    key_w = p.measure(key, 12, 500) + 18 if key else 0
    cy = y + h / 2 - (8 if caption else 0)
    left = x + (w - icon_w - label_w - key_w) / 2
    if icon:
        p.icon(icon, left + icon_size / 2, cy, icon_size, fg, face)
    p.text(left + icon_w, cy, label, size, 600, fg)
    if key:
        key_badge(view, left + icon_w + label_w + 8, cy, key, face)
    if caption:
        p.text(x + w / 2, cy + 18, caption, 12, 500, fg, anchor="center")


def flat(
    view,
    name,
    x,
    y,
    w,
    h,
    label,
    bg,
    action,
    *,
    selected=False,
    caption="",
    tip="",
    size=14,
    fade=1.0,
    enabled=True,
) -> None:
    """Кнопка в карточке с тонкой рамкой: «Реже точки», «−», варианты скорости."""
    p = view.p
    hovered = enabled and view.is_hover(name)
    fill = mix(theme.RAISED if (selected or hovered) else BG, BG, fade)
    line = theme.YELLOW if selected else theme.LINE
    p.rrect(x, y, w, h, 8, fill, bg, border=mix(line, BG, fade), bw=1)
    cy = y + h / 2 - (8 if caption else 0)
    p.text(x + w / 2, cy, label, size, 500, mix(theme.TEXT, BG, fade), anchor="center")
    if caption:
        p.text(x + w / 2, cy + 17, caption, 12, 500, mix(theme.MUTED, BG, fade), anchor="center")
    if enabled:
        view.add_area(name, x, y, w, h, action, tip)


def with_key(view, name, x, y, label, key, bg, action, *, tip="", fade=1.0, enabled=True) -> float:
    """Кнопка с клавишей справа в карточке: «Заново F9». x — правый край. Возвращает ширину."""
    p = view.p
    key_w = p.measure(key, 12, 500) + 10
    w = 12 + p.measure(label, 14, 500) + 8 + key_w + 8
    left = x - w
    hovered = enabled and view.is_hover(name)
    fill = mix(theme.RAISED if hovered else BG, BG, fade)
    p.rrect(left, y, w, 40, 8, fill, bg, border=mix(theme.LINE, BG, fade), bw=1)
    p.text(left + 12, y + 20, label, 14, 500, mix(theme.TEXT, BG, fade))
    cap = theme.LINE_STRONG if hovered else theme.RAISED
    key_badge(
        view, x - 8 - key_w, y + 20, key, fill, mix(cap, BG, fade), mix(theme.MUTED, BG, fade)
    )
    if enabled:
        view.add_area(name, left, y, w, 40, action, tip)
    return w
