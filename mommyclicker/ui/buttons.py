"""Кнопки из дизайна, нарисованные на холсте. fade — яркость (0.4, когда шаги затемнены)."""

from __future__ import annotations

from mommyclicker.ui import theme
from mommyclicker.ui.theme import BG, BORDER, mix

LIP = 5  # высота нижней грани у больших кнопок

STYLES = {
    # лицо, при наведении, грань, текст
    "yellow": (theme.YELLOW, theme.YELLOW_HOVER, theme.YELLOW_SHADOW, BG),
    "red": (theme.RED, theme.RED_HOVER, theme.RED_SHADOW, theme.WHITE),
    "dark": (theme.CARD, BORDER, theme.CARD_SHADOW, theme.TEXT),
}


def key_badge(view, x, cy, key: str, bg: str) -> float:
    """Плашка клавиши «F8». Возвращает ширину."""
    w = view.p.measure(key, 13, 600) + 12
    view.p.rrect(x, cy - 10, w, 20, 6, BG, bg)
    view.p.text(x + 6, cy, key, 13, 600, theme.YELLOW)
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
    r=18,
    lip=LIP,
    icon="",
    key="",
    caption="",
    tip="",
    enabled=True,
) -> None:
    """Большая кнопка с гранью: «Начать сбор [F8]», «Пауза / клавиша F8»."""
    p = view.p
    if enabled:
        face, hover, shadow, fg = STYLES[style]
        if view.is_hover(name):
            face = hover
        p.lip_rrect(x, y, w, h, r, lip, face, shadow, bg)
        view.add_area(name, x, y, w, h + lip, action, tip)
    else:
        face, fg = BORDER, theme.DISABLED_TEXT
        p.rrect(x, y, w, h, r, face, bg)
        key = ""  # на неактивной кнопке клавишу не показываем

    icon_w = size + 6 if icon else 0
    label_w = p.measure(label, size, 800)
    key_w = p.measure(key, 13, 600) + 18 if key else 0
    cy = y + h / 2 - (9 if caption else 0)
    left = x + (w - icon_w - label_w - key_w) / 2
    if icon:
        p.icon(icon, left + size / 2, cy, size, fg, face)
    p.text(left + icon_w, cy, label, size, 800, fg)
    if key:
        key_badge(view, left + icon_w + label_w + 6, cy, key, face)
    if caption:
        p.text(x + w / 2, cy + 20, caption, 13, 600, fg, anchor="center")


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
    """Тёмная кнопка в карточке: «Реже точки», «−», варианты скорости."""
    p = view.p
    hovered = enabled and view.is_hover(name)
    fill = BORDER if (selected or hovered) else BG
    if selected:
        p.rrect(x, y, w, h, 12, mix(fill, BG, fade), bg, border=mix(theme.YELLOW, BG, fade), bw=2)
    else:
        p.rrect(x, y, w, h, 12, mix(fill, BG, fade), bg)
    cy = y + h / 2 - (8 if caption else 0)
    p.text(x + w / 2, cy, label, size, 700, mix(theme.TEXT, BG, fade), anchor="center")
    if caption:
        p.text(x + w / 2, cy + 17, caption, 13, 500, mix(theme.MUTED, BG, fade), anchor="center")
    if enabled:
        view.add_area(name, x, y, w, h, action, tip)


def outline(view, name, x, y, label, key, bg, action, *, tip="", fade=1.0, enabled=True) -> float:
    """Кнопка с рамкой справа в карточке: «Заново F9». x — правый край. Возвращает ширину."""
    p = view.p
    w = p.measure(label, 15, 700) + p.measure(key, 13, 600) + 26
    left = x - w
    hovered = enabled and view.is_hover(name)
    fill = BORDER if hovered else bg
    p.rrect(left, y, w, 44, 12, fill, bg, border=mix(theme.TEXT, BG, fade), bw=2)
    p.text(left + 10, y + 22, label, 15, 700, mix(theme.TEXT, BG, fade))
    p.text(x - 10, y + 22, key, 13, 600, mix(theme.MUTED, BG, fade), anchor="e")
    if enabled:
        view.add_area(name, left, y, w, 44, action, tip)
    return w
