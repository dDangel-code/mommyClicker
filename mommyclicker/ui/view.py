"""Холст с нарисованными кнопками: наведение, нажатие, подсказки.

Кнопки — не виджеты Tk, а области на холсте: так дешевле и выглядит как в дизайне.
"""

from __future__ import annotations

import tkinter as tk

from mommyclicker.ui import theme, win
from mommyclicker.ui.painter import Painter
from mommyclicker.ui.theme import px

TOOLTIP_DELAY_MS = 600


class Area:
    def __init__(self, name, box, action, tip, tag):
        self.name = name
        self.box = box  # (x1, y1, x2, y2) в физических пикселях
        self.action = action
        self.tip = tip
        self.tag = tag


class Tooltip:
    """Подсказка у курсора, как в обычных программах Windows."""

    def __init__(self, master):
        self.master = master
        self.window = None
        self.timer = None

    def schedule(self, text: str) -> None:
        self.hide()
        if text:
            self.timer = self.master.after(TOOLTIP_DELAY_MS, lambda: self._show(text))

    def _show(self, text: str) -> None:
        x, y = self.master.winfo_pointerxy()
        self.window = tk.Toplevel(self.master)
        win.make_floating(self.window)
        label = tk.Label(
            self.window,
            text=text,
            font=theme.font(14, 500),
            bg=theme.TEXT,
            fg=theme.BG,
            padx=px(8),
            pady=px(5),
            wraplength=px(280),
            justify="left",
        )
        label.pack()
        self.window.geometry(f"+{x + px(14)}+{y + px(20)}")

    def hide(self) -> None:
        if self.timer:
            self.master.after_cancel(self.timer)
            self.timer = None
        if self.window:
            self.window.destroy()
            self.window = None


class CanvasView:
    def __init__(self, window):
        self.window = window
        self.canvas = tk.Canvas(window, highlightthickness=0, bd=0, bg=theme.KEY)
        self.canvas.pack(fill="both", expand=True)
        self.p = Painter(self.canvas)
        self.areas = []
        self.hover = None  # имя кнопки под мышкой
        self.pressed = None
        self.tooltip = Tooltip(window)
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Leave>", self._on_leave)
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)

    # Наследники перерисовывают окно здесь.
    def render(self) -> None:
        pass

    def on_background_press(self, event) -> None:
        pass

    def on_drag(self, event) -> None:
        pass

    def add_area(self, name: str, x, y, w, h, action, tip: str = "") -> None:
        box = (px(x), px(y), px(x + w), px(y + h))
        self.areas.append(Area(name, box, action, tip, self.p.tag))

    def clear(self, tag: str = "") -> None:
        """Стереть всё или только элементы с меткой tag."""
        self.canvas.delete(tag or "all")
        self.areas = [a for a in self.areas if tag and a.tag != tag]

    def is_hover(self, name: str) -> bool:
        return self.hover == name

    def _area_at(self, x: int, y: int):
        for area in reversed(self.areas):
            x1, y1, x2, y2 = area.box
            if x1 <= x < x2 and y1 <= y < y2:
                return area
        return None

    def _set_hover(self, area) -> None:
        name = area.name if area else None
        if name == self.hover:
            return
        self.hover = name
        self.canvas.configure(cursor="hand2" if area else "")
        self.tooltip.schedule(area.tip if area else "")
        self.render()

    def _on_motion(self, event) -> None:
        if self.pressed is None and event.state & 0x100:  # тянем с зажатой кнопкой
            self.on_drag(event)
            return
        self._set_hover(self._area_at(event.x, event.y))

    def _on_leave(self, event) -> None:
        self._set_hover(None)

    def _on_press(self, event) -> None:
        self.tooltip.hide()
        area = self._area_at(event.x, event.y)
        self.pressed = area.name if area else None
        if area is None:
            self.on_background_press(event)

    def _on_release(self, event) -> None:
        area = self._area_at(event.x, event.y)
        if area and area.name == self.pressed:
            self.pressed = None
            area.action()
        self.pressed = None
