"""Два обычных щелчка Windows остаются в игре."""

from __future__ import annotations

from mommyclicker.core import mouse

PROMPTS = ("Выберите первый объект", "Первая выбрана. Нажмите вторую")


class WindowsSelection:
    def __init__(self, root, changed, selected, cancelled):
        self.root = root
        self.changed = changed
        self.selected = selected
        self.cancelled = cancelled
        self.first = None
        self.down = self.pressed(1)
        self.point = None
        self.timer = root.after(10, self.poll)

    @staticmethod
    def pressed(button):
        return bool(mouse.user32.GetAsyncKeyState(button) & 0x8000)

    def poll(self):
        if self.pressed(2):
            self.cancel()
            return
        down = self.pressed(1)
        if down and not self.down:
            x, y = mouse.cursor_pos()
            if self.root.winfo_containing(x, y) is None:
                self.point = x, y
        if not down and self.down and self.point:
            point, self.point = self.point, None
            if self.first is not None:
                self.selected(self.first, point)
                return
            self.first = point
            self.changed()
        self.down = down
        self.timer = self.root.after(10, self.poll)

    def cancel(self):
        self.root.after_cancel(self.timer)
        self.cancelled()
