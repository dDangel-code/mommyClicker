"""Два клика по живой игре в сеансе GNOME с одним монитором."""

from __future__ import annotations

import logging
import tkinter as tk

from mommyclicker.ui.area import Drag


def matches(actual, target):
    return max(abs(a - b) for a, b in zip(actual, target)) <= 4


class LiveSelection:
    """Прозрачное окно получает только координаты выбора. Игра получает клик через портал."""

    def __init__(self, owner):
        self.owner = owner
        self.desktop = owner.desktop
        self.root = owner.root
        self.first = None
        self.busy = False
        self.width = self.root.winfo_screenwidth()
        self.height = self.root.winfo_screenheight()
        self.layer = tk.Toplevel(self.root)
        self.layer.withdraw()
        self.layer.overrideredirect(True)
        self.layer.geometry(f"{self.width}x{self.height}+0+0")
        self.layer.update_idletasks()
        self.layer.attributes("-alpha", 0.0)
        self.layer.attributes("-topmost", True)
        self.layer.bind("<ButtonPress-1>", self.press)
        self.layer.bind("<ButtonRelease-1>", self.release)
        self.layer.bind("<Button-3>", lambda e: self.cancel())
        self.layer.bind("<Escape>", lambda e: self.cancel())
        self.drag = Drag(self.layer, owner.diamond, self.area) if owner.drawing else None
        self.show()

    def area(self, first, last):
        if self.busy:
            return
        self.first = self.desktop.frame.map_point(*first, self.width, self.height)
        self.check(*last)

    def show(self):
        self.busy = False
        self.pressed = False
        self.layer.deiconify()
        # XWayland может сбросить непрозрачность до первого показа окна.
        self.layer.attributes("-alpha", 0.0)
        self.layer.lift()
        self.layer.focus_force()

    def press(self, event):
        self.pressed = not self.busy

    def release(self, event):
        if self.pressed:
            self.pressed = False
            self.mark(event)

    def mark(self, event):
        if self.busy:
            return
        x, y = event.x_root, event.y_root
        if (
            0 <= x - self.root.winfo_rootx() < self.root.winfo_width()
            and 0 <= y - self.root.winfo_rooty() < self.root.winfo_height()
        ):
            return
        self.check(x, y)

    def check(self, x, y):
        self.busy = True
        self.target = x, y
        frame = self.desktop.frame
        self.point = frame.map_point(x, y, self.width, self.height)
        # При дробном масштабе GNOME размер потока может отличаться от координат ввода.
        self.sizes = [self.desktop.relative_size]
        if self.desktop.relative_size is None and tuple(self.desktop.size) != (
            frame.width,
            frame.height,
        ):
            self.sizes.extend([tuple(self.desktop.size), (frame.width, frame.height)])
        self.probe()

    def probe(self):
        try:
            self.desktop.relative_size = self.sizes.pop(0)
            self.desktop.move(*self.point, probe=self.first is None or self.drag is not None)
            self.layer.after(65, self.verify)
        except Exception as error:
            logging.exception("Ошибка ввода в точке %s, экран %s", self.point, self.desktop.size)
            self.fail(error)

    def verify(self):
        actual = self.layer.winfo_pointerxy()
        if not matches(actual, self.target):
            logging.warning(
                "Проверка курсора: ожидалось %s, получено %s при %s, относительный ввод %s",
                self.target,
                actual,
                self.desktop.size,
                self.desktop.relative_size,
            )
            if self.sizes:
                self.probe()
            else:
                self.fail("Позиция мыши не совпала. Оставьте один монитор и повторите выбор.")
            return
        logging.info(
            "Точка %s, экран %s, относительный ввод %s",
            self.point,
            self.desktop.size,
            self.desktop.relative_size,
        )
        if self.drag:
            self.finish()
        else:
            self.layer.withdraw()
            self.layer.after(50, self.forward)

    def forward(self):
        try:
            self.desktop.click(*self.point, 1)
        except Exception as error:
            logging.exception("Ошибка ввода в точке %s, экран %s", self.point, self.desktop.size)
            self.fail(error)
            return
        if self.first is None:
            self.first = self.point
            self.owner.render()
            self.show()
        else:
            self.finish()

    def finish(self):
        self.layer.destroy()
        self.owner.finish_selection(self.first, self.point)
        self.root.focus_force()

    def cancel(self):
        if self.drag:
            self.drag.close()
        self.layer.destroy()
        self.owner.on_select_cancelled()

    def fail(self, error):
        self.cancel()
        self.owner.ask("Выбор остановлен", [("p", str(error))])
