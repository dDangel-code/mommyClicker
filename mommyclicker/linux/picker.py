"""Две отметки на стоп-кадре или проверка маршрута без ввода."""

from __future__ import annotations

import tkinter as tk

from mommyclicker.core.harvest import plan
from mommyclicker.linux.capture import preview
from mommyclicker.ui import theme
from mommyclicker.ui.select_overlay import PROMPTS


class Picker:
    def __init__(self, root, frame, callback, cancel, prompts=PROMPTS):
        self.frame = frame
        self.callback = callback
        self.on_cancel = cancel
        self.prompts = prompts
        self.first = None
        self.top = tk.Toplevel(root, bg=theme.BG)
        self.top.title("mommyClicker · Выбор участка")
        self.top.attributes("-topmost", True)
        self.top.protocol("WM_DELETE_WINDOW", self.cancel)
        self.top.bind("<Escape>", lambda e: self.cancel())
        self.top.bind("<Button-3>", lambda e: self.cancel())
        self.label = tk.Label(
            self.top,
            bg=theme.BG,
            fg=theme.YELLOW,
            text=prompts[0],
            font=theme.font(16, 600),
            pady=theme.px(8),
        )
        self.label.pack()
        scale = min(
            theme.scale,
            (root.winfo_screenwidth() - theme.px(48)) / frame.width,
            (root.winfo_screenheight() - theme.px(180)) / frame.height,
        )
        self.w, self.h = max(1, int(frame.width * scale)), max(1, int(frame.height * scale))
        self.photo = tk.PhotoImage(data=preview(frame, self.w, self.h))
        self.canvas = tk.Canvas(
            self.top, width=self.w, height=self.h, highlightthickness=0, cursor="crosshair", bd=0
        )
        self.canvas.pack()
        self.canvas.create_image(0, 0, image=self.photo, anchor="nw")
        self.canvas.bind("<ButtonRelease-1>", self.click)
        tk.Label(
            self.top,
            text="Esc или правая кнопка — закрыть",
            bg=theme.BG,
            fg=theme.MUTED,
            font=theme.font(14, 500),
            pady=theme.px(4),
        ).pack()
        self.top.resizable(False, False)
        self.top.after_idle(self.top.focus_force)

    def click(self, event):
        x, y = event.x, event.y
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        point = self.frame.map_point(x, y, self.w, self.h)
        if self.first is None:
            self.canvas.delete("marks")
            self.first = point
            self.canvas.create_oval(
                x - 5, y - 5, x + 5, y + 5, outline=theme.YELLOW, width=2, tags="marks"
            )
            self.label.config(text=self.prompts[1])
        else:
            first, self.first = self.first, None
            self.callback(first, point)

    def cancel(self):
        self.top.destroy()
        self.on_cancel()


class ScreenshotTest(Picker):
    def __init__(self, root, frame):
        super().__init__(root, frame, self.selected, root.destroy)
        self.top.title("mommyClicker · Проверка без кликов")
        self.field = None
        self.diamond = True
        bar = tk.Frame(self.top, bg=theme.BG)
        bar.pack(pady=theme.px(5))
        for text, action in [
            ("Ромбом", lambda: self.reset(True)),
            ("Прямые ряды", lambda: self.reset(False)),
            ("Закрыть", self.cancel),
        ]:
            tk.Button(
                bar,
                text=text,
                command=action,
                bg=theme.CARD,
                fg=theme.TEXT,
                font=theme.font(14, 500),
            ).pack(side="left")

    def reset(self, diamond):
        self.diamond = diamond
        self.first = self.field = None
        self.canvas.delete("marks")
        self.prompts = PROMPTS
        self.label.config(text=PROMPTS[0])

    def selected(self, first, last):
        grid, _ = plan(self.frame, first, last, self.diamond)
        self.canvas.delete("marks")
        self.label.config(
            text=f"Без кликов · {grid.cols} × {grid.rows} · {grid.count} мест. "
            "Для нового участка отметьте два угла"
        )
        for x, y in grid.points():
            x, y = x * self.w / self.frame.width, y * self.h / self.frame.height
            r = theme.px(3)
            self.canvas.create_oval(
                x - r, y - r, x + r, y + r, fill=theme.YELLOW, outline=theme.BG, tags="marks"
            )
