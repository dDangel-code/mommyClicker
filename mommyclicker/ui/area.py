"""Выделение грядки перетягиванием без нажатий в игре."""

from __future__ import annotations

import sys
import tkinter as tk

from mommyclicker.core.geometry import make_grid
from mommyclicker.ui import theme


def outline(first, last, diamond):
    grid = make_grid(first, last, 1, diamond=diamond)
    (dx, dy), (rx, ry) = grid.axes
    x, y = first
    if grid.cols == 1 or grid.rows == 1:
        # Для одного ряда оставляем видимую полосу вдоль линии.
        a, b = last
        ox, oy = (0, 4) if abs(a - x) >= abs(b - y) else (4, 0)
        return (x - ox, y - oy, a - ox, b - oy, a + ox, b + oy, x + ox, y + oy)
    return (x, y, round(x + dx), round(y + dy), *last, round(x + rx), round(y + ry))


class Highlight:
    def __init__(self, layer):
        self.window = tk.Toplevel(layer)
        self.window.withdraw()
        self.window.overrideredirect(True)
        self.window.geometry(layer.geometry())
        self.window.attributes("-topmost", True)
        self.window.configure(bg="#45E69B")
        self.window.attributes("-alpha", 0.0)
        self.window.deiconify()
        self.window.update_idletasks()
        self.window.attributes("-alpha", 0.0)
        self.shape = None
        if sys.platform == "linux":
            from mommyclicker.linux.shape import Shape

            self.shape = Shape(self.window)
        else:
            self.window.attributes("-transparentcolor", theme.KEY)
            self.canvas = tk.Canvas(self.window, bg=theme.KEY, highlightthickness=0)
            self.canvas.pack(fill="both", expand=True)

    def update(self, coords):
        if self.shape:
            self.shape.update(coords)
        else:
            self.canvas.delete("all")
            self.canvas.create_polygon(*coords, fill="#45E69B")
        self.window.attributes("-alpha", 0.32)

    def close(self):
        if self.shape:
            self.shape.close()
        self.window.destroy()


class Drag:
    def __init__(self, layer, diamond, selected):
        self.layer = layer
        self.diamond = diamond
        self.selected = selected
        self.first = None
        self.highlight = None
        layer.bind("<ButtonPress-1>", self.press)
        layer.bind("<B1-Motion>", self.move)
        layer.bind("<ButtonRelease-1>", self.release)

    def press(self, event):
        self.first = event.x, event.y

    def move(self, event):
        if self.first is None:
            return
        if self.highlight is None:
            self.highlight = Highlight(self.layer)
            self.layer.lift()
            self.layer.focus_force()
        self.highlight.update(outline(self.first, (event.x, event.y), self.diamond))

    def close(self):
        if self.highlight:
            self.highlight.close()
            self.highlight = None

    def release(self, event):
        if self.first is None:
            return
        first, self.first = self.first, None
        self.close()
        last = (
            max(0, min(self.layer.winfo_width() - 1, event.x)),
            max(0, min(self.layer.winfo_height() - 1, event.y)),
        )
        if first != last:
            self.selected(first, last)


class WindowsArea:
    first = None

    def __init__(self, owner):
        self.owner = owner
        self.layer = tk.Toplevel(owner.root)
        self.layer.overrideredirect(True)
        w, h = owner.root.winfo_screenwidth(), owner.root.winfo_screenheight()
        self.layer.geometry(f"{w}x{h}+0+0")
        self.layer.attributes("-topmost", True)
        self.layer.attributes("-alpha", 0.01)
        self.layer.bind("<Button-3>", lambda e: self.cancel())
        self.drag = Drag(self.layer, owner.diamond, self.finish)

    def finish(self, first, last):
        self.layer.destroy()
        self.owner.root.update_idletasks()
        self.owner.finish_selection(first, last)

    def cancel(self):
        self.drag.close()
        self.layer.destroy()
        self.owner.on_select_cancelled()
